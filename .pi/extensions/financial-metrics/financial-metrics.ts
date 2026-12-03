import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { Type } from "@sinclair/typebox";
import { execFileSync } from "node:child_process";
import path from "node:path";

export default function financialMetricsExtension(
  pi: ExtensionAPI,
) {
  pi.registerTool({
    name: "financial_metrics",

    label: "Financial Metrics",

    description:
      "Calculate financial ratios, growth rates, valuation metrics, cash flow metrics, ROIC, owner earnings and quality scores from raw company financial data.",

    parameters: Type.Object({
      financialData: Type.Object(
        {},
        {
          additionalProperties: true,
          description:
            "Raw company financial data collected from Yahoo Finance, SEC filings or other sources.",
        },
      ),
    }),

    async execute(_toolCallId, params) {
      const scriptPath = path.join(
        import.meta.dirname,
        "calculate_financial_metrics.py",
      );

      try {
        const output = execFileSync(
          "python3",
          [scriptPath],
          {
            input: JSON.stringify(params.financialData),
            encoding: "utf8",
            maxBuffer: 10 * 1024 * 1024,
          },
        );

        return JSON.parse(output);
      } catch (error) {
        return {
          success: false,
          error: String(error),
        };
      }
    },
  });
}