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
      "Calculate financial metrics from raw_data.json. Provide its absolute path; computed_data.json is written beside it.",

    parameters: Type.Object({
      raw_data_path: Type.String({
        description: "Absolute path to raw_data.json.",
      }),
    }),

    async execute(_toolCallId, params) {
      const scriptPath = path.join(
        import.meta.dirname,
        "calculate_financial_metrics.py",
      );

      try {
        const output = execFileSync(
          "python",
          [scriptPath, params.raw_data_path],
          {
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