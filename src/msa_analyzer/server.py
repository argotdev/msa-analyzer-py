"""MSA Analyzer MCP Server."""

import asyncio
from typing import Literal

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from .constants import (
    CLAUSE_TYPES,
    COMPLIANCE_FRAMEWORKS,
    MSA_CLAUSE_CATEGORIES,
)
from .documents import (
    get_docs_folder,
    list_documents,
    read_document,
    search_documents,
)
from .prompts import (
    build_analysis_prompt,
    build_clause_analysis_prompt,
    build_compliance_check_prompt,
    build_extraction_prompt,
    build_market_comparison_prompt,
    build_negotiation_playbook_prompt,
    build_redline_prompt,
    build_risk_assessment_prompt,
)

# Type aliases for parameters
ClauseType = Literal[
    "indemnification",
    "limitation_of_liability",
    "data_protection",
    "intellectual_property",
    "termination",
    "service_level",
    "payment",
    "insurance",
    "governing_law",
    "confidentiality",
]
PartyRole = Literal["customer", "vendor"]
Aggressiveness = Literal["conservative", "balanced", "aggressive"]
OutputFormat = Literal["summary", "term_sheet", "checklist"]
RiskTolerance = Literal["low", "medium", "high"]
Priority = Literal["must_have", "nice_to_have", "negotiable"]
Leverage = Literal["low", "medium", "high"]
ComplianceFramework = Literal["GDPR", "HIPAA", "SOC2", "PCI-DSS", "CCPA", "ISO27001", "FEDRAMP"]

server = Server("msa-analyzer")


def make_text_response(text: str) -> list[TextContent]:
    """Create a standard text response."""
    return [TextContent(type="text", text=text)]


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools."""
    docs_folder = get_docs_folder()

    return [
        # Document access tools
        Tool(
            name="list_documents",
            description=f"List all contract documents in the configured documents folder ({docs_folder}). Returns file names, sizes, and modification dates. Supports PDF, TXT, and MD files.",
            inputSchema={
                "type": "object",
                "properties": {
                    "subfolder": {
                        "type": "string",
                        "description": "Optional subfolder within the documents directory to list",
                    },
                },
            },
        ),
        Tool(
            name="read_document",
            description="Read and extract text content from a contract document. Supports PDF, TXT, and MD files. Returns the full text content for analysis.",
            inputSchema={
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "The filename to read (including extension), relative to the documents folder",
                    },
                },
                "required": ["filename"],
            },
        ),
        Tool(
            name="search_documents",
            description="Search for specific terms or phrases across all documents in the folder. Returns matching excerpts with context.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search term or phrase to find in documents",
                    },
                    "case_sensitive": {
                        "type": "boolean",
                        "description": "Whether the search should be case-sensitive",
                        "default": False,
                    },
                    "context_lines": {
                        "type": "integer",
                        "description": "Number of lines of context to include around matches",
                        "default": 2,
                    },
                },
                "required": ["query"],
            },
        ),
        # Analysis tools
        Tool(
            name="analyze_msa",
            description="Perform comprehensive analysis of a Master Service Agreement. Provide the full contract text and receive analysis across all major clause categories with risk flags and recommendations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "contract_text": {
                        "type": "string",
                        "description": "The full text of the MSA or vendor contract to analyze",
                    },
                    "contract_value": {
                        "type": "integer",
                        "description": "Annual contract value in USD for liability cap analysis",
                    },
                    "party_role": {
                        "type": "string",
                        "enum": ["customer", "vendor"],
                        "description": "Your role in the contract - affects risk assessment perspective",
                        "default": "customer",
                    },
                },
                "required": ["contract_text"],
            },
        ),
        Tool(
            name="analyze_clause",
            description="Deep-dive analysis of a specific MSA clause type. Use this for detailed review of a particular section like indemnification or limitation of liability.",
            inputSchema={
                "type": "object",
                "properties": {
                    "clause_text": {
                        "type": "string",
                        "description": "The text of the specific clause to analyze",
                    },
                    "clause_type": {
                        "type": "string",
                        "enum": CLAUSE_TYPES,
                        "description": "The type of clause being analyzed",
                    },
                    "contract_value": {
                        "type": "integer",
                        "description": "Annual contract value in USD for context",
                    },
                    "party_role": {
                        "type": "string",
                        "enum": ["customer", "vendor"],
                        "description": "Your role in the contract",
                        "default": "customer",
                    },
                },
                "required": ["clause_text", "clause_type"],
            },
        ),
        Tool(
            name="compare_to_market",
            description="Compare a specific contract provision against market standard terms. Helps identify if terms are favorable, at market, or unfavorable.",
            inputSchema={
                "type": "object",
                "properties": {
                    "clause_text": {
                        "type": "string",
                        "description": "The contract clause text to compare",
                    },
                    "clause_type": {
                        "type": "string",
                        "enum": CLAUSE_TYPES,
                        "description": "The type of clause",
                    },
                    "industry_context": {
                        "type": "string",
                        "description": "Industry context (e.g., 'SaaS', 'healthcare', 'financial services')",
                    },
                },
                "required": ["clause_text", "clause_type"],
            },
        ),
        Tool(
            name="suggest_redlines",
            description="Generate specific redline/markup suggestions to improve contract terms from your perspective. Provides alternative language you can propose.",
            inputSchema={
                "type": "object",
                "properties": {
                    "clause_text": {
                        "type": "string",
                        "description": "The original clause text to redline",
                    },
                    "clause_type": {
                        "type": "string",
                        "enum": CLAUSE_TYPES,
                        "description": "The type of clause",
                    },
                    "party_role": {
                        "type": "string",
                        "enum": ["customer", "vendor"],
                        "description": "Your role - redlines will favor your position",
                        "default": "customer",
                    },
                    "aggressiveness": {
                        "type": "string",
                        "enum": ["conservative", "balanced", "aggressive"],
                        "description": "How aggressively to push for favorable terms",
                        "default": "balanced",
                    },
                },
                "required": ["clause_text", "clause_type"],
            },
        ),
        Tool(
            name="extract_key_terms",
            description="Extract and summarize the key commercial and legal terms from an MSA. Useful for creating a term sheet summary or deal comparison.",
            inputSchema={
                "type": "object",
                "properties": {
                    "contract_text": {
                        "type": "string",
                        "description": "The full MSA text to extract terms from",
                    },
                    "output_format": {
                        "type": "string",
                        "enum": ["summary", "term_sheet", "checklist"],
                        "description": "Output format: summary narrative, structured term sheet, or review checklist",
                        "default": "summary",
                    },
                },
                "required": ["contract_text"],
            },
        ),
        Tool(
            name="assess_risk",
            description="Generate a risk assessment scorecard for the MSA. Identifies high, medium, and low risk provisions with explanations.",
            inputSchema={
                "type": "object",
                "properties": {
                    "contract_text": {
                        "type": "string",
                        "description": "The MSA text to assess",
                    },
                    "party_role": {
                        "type": "string",
                        "enum": ["customer", "vendor"],
                        "description": "Your role in the contract",
                        "default": "customer",
                    },
                    "risk_tolerance": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Your organization's risk tolerance level",
                        "default": "medium",
                    },
                },
                "required": ["contract_text"],
            },
        ),
        Tool(
            name="check_compliance",
            description="Check if the MSA meets specific regulatory or compliance requirements (GDPR, HIPAA, SOC2, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "contract_text": {
                        "type": "string",
                        "description": "The MSA text to check",
                    },
                    "compliance_frameworks": {
                        "type": "array",
                        "items": {"type": "string", "enum": COMPLIANCE_FRAMEWORKS},
                        "description": "Compliance frameworks to check against",
                    },
                },
                "required": ["contract_text", "compliance_frameworks"],
            },
        ),
        Tool(
            name="negotiation_playbook",
            description="Generate a negotiation strategy and talking points for specific contract provisions. Includes fallback positions and deal-breakers.",
            inputSchema={
                "type": "object",
                "properties": {
                    "clause_text": {
                        "type": "string",
                        "description": "The clause to negotiate",
                    },
                    "clause_type": {
                        "type": "string",
                        "enum": CLAUSE_TYPES,
                        "description": "The type of clause",
                    },
                    "party_role": {
                        "type": "string",
                        "enum": ["customer", "vendor"],
                        "description": "Your role",
                        "default": "customer",
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["must_have", "nice_to_have", "negotiable"],
                        "description": "How important is improving this clause",
                        "default": "must_have",
                    },
                    "leverage": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Your negotiating leverage in this deal",
                        "default": "medium",
                    },
                },
                "required": ["clause_text", "clause_type"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        # Document access tools
        if name == "list_documents":
            subfolder = arguments.get("subfolder")
            documents, abs_path = list_documents(subfolder)

            file_count = sum(1 for d in documents if d.type == "file")
            folder_count = sum(1 for d in documents if d.type == "folder")

            docs_list = [
                {
                    "name": d.name,
                    "type": d.type,
                    **({"extension": d.extension} if d.extension else {}),
                    **({"size": d.size} if d.size else {}),
                    **({"modified": d.modified} if d.modified else {}),
                }
                for d in documents
            ]

            import json

            return make_text_response(
                f"Found {file_count} document(s) and {folder_count} folder(s) in {abs_path}\n\n"
                f"{json.dumps(docs_list, indent=2)}"
            )

        elif name == "read_document":
            filename = arguments["filename"]
            file_info, content = read_document(filename)

            return make_text_response(
                f"Document: {file_info.name}\n"
                f"Size: {file_info.size / 1024:.1f} KB\n"
                f"Modified: {file_info.modified.isoformat()}\n"
                f"---\n\n{content}"
            )

        elif name == "search_documents":
            query = arguments["query"]
            case_sensitive = arguments.get("case_sensitive", False)
            context_lines = arguments.get("context_lines", 2)

            results = search_documents(query, case_sensitive, context_lines)

            if not results:
                return make_text_response(f'No matches found for "{query}" in any documents.')

            output = f'Found matches in {len(results)} document(s) for "{query}":\n\n'

            for result in results:
                output += f"## {result.file}\n"
                for match in result.matches:
                    output += f"\n**Line {match.line_number}:**\n```\n{match.excerpt}\n```\n"
                output += "\n---\n\n"

            return make_text_response(output)

        # Analysis tools
        elif name == "analyze_msa":
            contract_text = arguments["contract_text"]
            contract_value = arguments.get("contract_value")
            party_role = arguments.get("party_role", "customer")

            prompt = build_analysis_prompt(contract_text, contract_value, party_role)
            return make_text_response(prompt)

        elif name == "analyze_clause":
            clause_text = arguments["clause_text"]
            clause_type = arguments["clause_type"]
            contract_value = arguments.get("contract_value")
            party_role = arguments.get("party_role", "customer")

            category = MSA_CLAUSE_CATEGORIES[clause_type]
            prompt = build_clause_analysis_prompt(
                clause_text, category, contract_value, party_role
            )
            return make_text_response(prompt)

        elif name == "compare_to_market":
            clause_text = arguments["clause_text"]
            clause_type = arguments["clause_type"]
            industry_context = arguments.get("industry_context")

            category = MSA_CLAUSE_CATEGORIES[clause_type]
            prompt = build_market_comparison_prompt(
                clause_text, category, clause_type, industry_context
            )
            return make_text_response(prompt)

        elif name == "suggest_redlines":
            clause_text = arguments["clause_text"]
            clause_type = arguments["clause_type"]
            party_role = arguments.get("party_role", "customer")
            aggressiveness = arguments.get("aggressiveness", "balanced")

            category = MSA_CLAUSE_CATEGORIES[clause_type]
            prompt = build_redline_prompt(clause_text, category, party_role, aggressiveness)
            return make_text_response(prompt)

        elif name == "extract_key_terms":
            contract_text = arguments["contract_text"]
            output_format = arguments.get("output_format", "summary")

            prompt = build_extraction_prompt(contract_text, output_format)
            return make_text_response(prompt)

        elif name == "assess_risk":
            contract_text = arguments["contract_text"]
            party_role = arguments.get("party_role", "customer")
            risk_tolerance = arguments.get("risk_tolerance", "medium")

            prompt = build_risk_assessment_prompt(contract_text, party_role, risk_tolerance)
            return make_text_response(prompt)

        elif name == "check_compliance":
            contract_text = arguments["contract_text"]
            frameworks = arguments["compliance_frameworks"]

            prompt = build_compliance_check_prompt(contract_text, frameworks)
            return make_text_response(prompt)

        elif name == "negotiation_playbook":
            clause_text = arguments["clause_text"]
            clause_type = arguments["clause_type"]
            party_role = arguments.get("party_role", "customer")
            priority = arguments.get("priority", "must_have")
            leverage = arguments.get("leverage", "medium")

            category = MSA_CLAUSE_CATEGORIES[clause_type]
            prompt = build_negotiation_playbook_prompt(
                clause_text, category, party_role, priority, leverage
            )
            return make_text_response(prompt)

        else:
            return make_text_response(f"Unknown tool: {name}")

    except FileNotFoundError as e:
        return make_text_response(f"Error: {e}")
    except ValueError as e:
        return make_text_response(f"Error: {e}")
    except Exception as e:
        return make_text_response(f"Error: {type(e).__name__}: {e}")


async def run_server():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main():
    """Entry point."""
    asyncio.run(run_server())


if __name__ == "__main__":
    main()
