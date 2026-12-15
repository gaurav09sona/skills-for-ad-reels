import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

import { suggestDesignSystem } from "./tools/suggestDesignSystem.js";
import { transformComponent } from "./tools/transformComponent.js";
import { generateLogo } from "./tools/generateLogo.js";
import { injectAnimations } from "./tools/injectAnimations.js";
import { searchPalettes } from "./tools/searchPalettes.js";
import { generateIcon } from "./tools/generateIcon.js";
import { BetterUIError, validateRequired, validateHexColor } from "./errors.js";

const server = new Server(
  {
    name: "better-ui-ux",
    version: "1.0.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

/**
 * List available tools.
 */
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "suggest_design_system",
        description:
          "Returns multiple curated design system candidates (fonts, palette, icons, type scale). " +
          "ALWAYS ask the user for project type, industry, mood, and audience BEFORE calling this tool. " +
          "Use customColors parameter to honor exact user-specified colors.",
        inputSchema: {
          type: "object",
          properties: {
            projectName: { type: "string", description: "The name of the project" },
            description: { type: "string", description: "Brief description of the project" },
            mood: {
              type: "string",
              enum: [
                "corporate", "playful", "minimal", "modern", "elegant",
                "brutalist", "saas", "creative", "luxury", "tech",
                "health", "education", "gaming", "fintech",
              ],
              default: "minimal",
              description: "The mood/tone of the project",
            },
            customColors: {
              type: "object",
              description: "Optional exact colors to use instead of suggested palette. " +
                "If provided, these colors are used EXACTLY — never overridden.",
              properties: {
                primary: { type: "string", description: "Primary color hex code (e.g. #FF5733)" },
                secondary: { type: "string", description: "Secondary color hex code" },
                accent: { type: "string", description: "Accent color hex code" },
                background: { type: "string", description: "Background color hex code" },
                text: { type: "string", description: "Text color hex code" },
              },
            },
          },
          required: ["projectName"],
        },
      },
      {
        name: "search_palettes",
        description:
          "Search the curated palette database (172 palettes with WCAG + harmony metadata). " +
          "Use 2-5 specific keywords. Do NOT use vague queries like 'nice colors'.",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Search query with 2-5 keywords (e.g. 'fintech dark modern', 'healthcare calming')",
            },
            limit: {
              type: "number",
              default: 10,
              description: "Maximum number of results to return",
            },
          },
          required: ["query"],
        },
      },
      {
        name: "transform_component",
        description: "Applies one of 4 preset style classes (glassmorphism/neumorphism/brutalist/minimal animated) via HTML class injection. For fully custom styling use design tokens instead.",
        inputSchema: {
          type: "object",
          properties: {
            sourceCode: {
              type: "string",
              description: "HTML/JSX code to transform",
            },
            targetStyle: {
              type: "string",
              enum: ["glassmorphism", "neumorphism", "brutalist", "minimal animated"],
              default: "glassmorphism",
              description: "The visual style to apply",
            },
          },
          required: ["sourceCode"],
        },
      },
      {
        name: "generate_logo",
        description: "Generates a minimal placeholder SVG logo from 3 fixed templates (minimal/geometric/abstract). Not AI generation. Do not call if user already has a logo.",
        inputSchema: {
          type: "object",
          properties: {
            companyName: { type: "string", description: "Company or project name" },
            style: {
              type: "string",
              enum: ["minimal", "geometric", "abstract"],
              default: "minimal",
              description: "Logo style",
            },
          },
          required: ["companyName"],
        },
      },
      {
        name: "generate_icon",
        description:
          "Creates a parametric SVG icon from 114 shape-composed icons with animated variants.",
        inputSchema: {
          type: "object",
          properties: {
            iconName: {
              type: "string",
              description: "Name of the icon template (e.g. 'home', 'search', 'heart', 'zap')",
            },
            color: {
              type: "string",
              description: "Color hex code (default: #111827). Must be valid hex.",
            },
            size: {
              type: "number",
              description: "Icon size in pixels (default: 24)",
            },
            strokeWidth: {
              type: "number",
              description: "Stroke width for line icons (default: 2)",
            },
            fill: {
              type: "boolean",
              description: "Whether to fill the icon shapes (default: false, outline only)",
            },
            animated: {
              type: "boolean",
              description: "Whether to add CSS animation (default: false)",
            },
            animationType: {
              type: "string",
              enum: ["spin", "bounce", "draw", "pulse"],
              description: "Type of animation to apply",
            },
          },
          required: ["iconName"],
        },
      },
      {
        name: "inject_animations",
        description:
          "Adds GSAP + ScrollTrigger powered scroll-reveal, stagger, pin-scrub, and hover animations to HTML code.",
        inputSchema: {
          type: "object",
          properties: {
            htmlCode: {
              type: "string",
              description: "HTML code to add animations to",
            },
            type: {
              type: "string",
              enum: ["scroll-reveal", "stagger", "pin-scrub", "hover-lift", "combination"],
              default: "scroll-reveal",
              description: "Type of animation to inject",
            },
            duration: {
              type: "number",
              description: "Animation duration in seconds (default: 0.8)",
            },
            ease: {
              type: "string",
              description: "GSAP ease function name (default: power3.out)",
            },
            yOffset: {
              type: "number",
              description: "Y offset for reveal animations in pixels (default: 40)",
            },
            staggerDelay: {
              type: "number",
              description: "Stagger delay between elements in seconds (default: 0.1)",
            },
          },
          required: ["htmlCode"],
        },
      },
    ],
  };
});

/**
 * Handle tool execution with typed error handling.
 */
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "suggest_design_system": {
        const { projectName, description, mood, customColors } = args as any;
        validateRequired(projectName, "projectName");
        const result = await suggestDesignSystem(projectName, description, mood, customColors);
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      }

      case "search_palettes": {
        const { query, limit } = args as any;
        validateRequired(query, "query");
        const result = await searchPalettes(query, limit);
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      }

      case "transform_component": {
        const { sourceCode, targetStyle } = args as any;
        validateRequired(sourceCode, "sourceCode");
        const result = await transformComponent(sourceCode, targetStyle);
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      }

      case "generate_logo": {
        const { companyName, style } = args as any;
        validateRequired(companyName, "companyName");
        const result = await generateLogo(companyName, style);
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      }

      case "generate_icon": {
        const { iconName, color, size, strokeWidth, fill, animated, animationType } = args as any;
        validateRequired(iconName, "iconName");
        if (color) validateHexColor(color, "color");
        const result = await generateIcon(iconName, {
          color,
          size,
          strokeWidth,
          fill,
          animated,
          animationType,
        });
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      }

      case "inject_animations": {
        const { htmlCode, type, duration, ease, yOffset, staggerDelay } = args as any;
        validateRequired(htmlCode, "htmlCode");
        const result = await injectAnimations(htmlCode, {
          type,
          duration,
          ease,
          yOffset,
          staggerDelay,
        });
        return { content: [{ type: "text", text: JSON.stringify(result, null, 2) }] };
      }

      default:
        throw new BetterUIError(
          "MISSING_REQUIRED_PARAM" as any,
          `Unknown tool: ${name}`,
          `Tool "${name}" does not exist. Check available tools.`,
          { name }
        );
    }
  } catch (error: any) {
    // Typed error handling — no more swallowed catch blocks
    if (error instanceof BetterUIError) {
      return {
        content: [{ type: "text", text: JSON.stringify(error.toJSON(), null, 2) }],
        isError: true,
      };
    }
    // Fallback for unexpected errors
    return {
      content: [{
        type: "text",
        text: JSON.stringify({
          error: true,
          code: "UNEXPECTED_ERROR",
          message: error.message || String(error),
          userMessage: "An unexpected error occurred. Please try again.",
        }, null, 2),
      }],
      isError: true,
    };
  }
});

/**
 * Start the server using stdio transport.
 */
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Better-UI-UX MCP server running on stdio");
}

main().catch((error) => {
  console.error("Server error:", error);
  process.exit(1);
});
