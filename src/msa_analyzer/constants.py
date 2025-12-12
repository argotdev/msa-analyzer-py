"""Constants for MSA analysis including clause categories and market standards."""

from typing import TypedDict


class ClauseCategory(TypedDict):
    name: str
    description: str
    risk_factors: list[str]


class MarketStandard(TypedDict):
    favorable: str
    market: str
    unfavorable: str


MSA_CLAUSE_CATEGORIES: dict[str, ClauseCategory] = {
    "indemnification": {
        "name": "Indemnification",
        "description": "Provisions requiring one party to compensate the other for losses",
        "risk_factors": [
            "Unlimited indemnification obligations",
            "Indemnification for third-party IP claims",
            "Broad indemnification triggers",
            "Lack of mutual indemnification",
            "No cap on indemnification liability",
        ],
    },
    "limitation_of_liability": {
        "name": "Limitation of Liability",
        "description": "Caps and exclusions on damages recoverable",
        "risk_factors": [
            "Low liability cap relative to contract value",
            "Exclusion of consequential damages",
            "Carve-outs that favor vendor",
            "No floor on liability cap",
            "Liability cap applies to indemnification",
        ],
    },
    "data_protection": {
        "name": "Data Protection & Privacy",
        "description": "Handling of confidential and personal data",
        "risk_factors": [
            "Inadequate data security requirements",
            "Broad data usage rights for vendor",
            "Weak breach notification obligations",
            "Missing DPA or SCCs for international transfers",
            "No audit rights for data handling",
        ],
    },
    "intellectual_property": {
        "name": "Intellectual Property",
        "description": "Ownership and licensing of IP created or used",
        "risk_factors": [
            "Vendor retains ownership of custom work",
            "Broad license grants to vendor",
            "No IP indemnification",
            "Work-for-hire provisions missing",
            "Pre-existing IP not carved out",
        ],
    },
    "termination": {
        "name": "Termination",
        "description": "Rights to end the agreement and consequences",
        "risk_factors": [
            "No termination for convenience",
            "Long notice periods",
            "Termination fees or penalties",
            "No cure period for breach",
            "Inadequate transition assistance",
        ],
    },
    "service_level": {
        "name": "Service Levels & Performance",
        "description": "SLAs, uptime commitments, and remedies",
        "risk_factors": [
            "Low uptime commitments",
            "Service credits as sole remedy",
            "Exclusions that gut SLA protections",
            "No escalation procedures",
            "Measurement methodology favors vendor",
        ],
    },
    "payment": {
        "name": "Payment Terms",
        "description": "Pricing, invoicing, and payment obligations",
        "risk_factors": [
            "Auto-renewal without notice",
            "Price increase provisions",
            "Acceleration clauses",
            "Disputed invoice procedures favor vendor",
            "True-up provisions",
        ],
    },
    "insurance": {
        "name": "Insurance Requirements",
        "description": "Coverage requirements and proof of insurance",
        "risk_factors": [
            "Inadequate coverage limits",
            "Missing cyber liability coverage",
            "No additional insured requirement",
            "No notice of cancellation",
            "Self-insurance not addressed",
        ],
    },
    "governing_law": {
        "name": "Governing Law & Dispute Resolution",
        "description": "Jurisdiction, venue, and dispute procedures",
        "risk_factors": [
            "Unfavorable jurisdiction",
            "Mandatory arbitration",
            "Class action waiver",
            "Jury trial waiver",
            "Prevailing party attorneys' fees",
        ],
    },
    "confidentiality": {
        "name": "Confidentiality",
        "description": "Protection of confidential information",
        "risk_factors": [
            "Asymmetric confidentiality obligations",
            "Broad exceptions to confidentiality",
            "Short confidentiality period",
            "No return/destruction of confidential info",
            "Residuals clause",
        ],
    },
}

MARKET_STANDARDS: dict[str, MarketStandard] = {
    "limitation_of_liability": {
        "favorable": "2-3x annual contract value",
        "market": "1x annual contract value",
        "unfavorable": "Fees paid in prior 12 months",
    },
    "termination": {
        "favorable": "30 days",
        "market": "60-90 days",
        "unfavorable": "180+ days",
    },
    "service_level": {
        "favorable": "99.99%",
        "market": "99.9%",
        "unfavorable": "99.5% or lower",
    },
    "data_protection": {
        "favorable": "24-48 hours",
        "market": "72 hours",
        "unfavorable": "Without undue delay / no timeline",
    },
    "confidentiality": {
        "favorable": "5+ years or perpetual for trade secrets",
        "market": "3-5 years",
        "unfavorable": "1-2 years",
    },
}

COMPLIANCE_REQUIREMENTS: dict[str, list[str]] = {
    "GDPR": [
        "Data processing agreement (Article 28)",
        "Sub-processor requirements",
        "Data subject rights support",
        "Breach notification (72 hours)",
        "International transfer mechanisms (SCCs)",
        "Data deletion/return on termination",
    ],
    "HIPAA": [
        "Business Associate Agreement",
        "PHI safeguards",
        "Breach notification requirements",
        "Minimum necessary standard",
        "Audit rights",
        "Subcontractor flow-down",
    ],
    "SOC2": [
        "Security controls commitments",
        "Availability commitments",
        "Confidentiality provisions",
        "Annual audit/report provision",
        "Incident response procedures",
    ],
    "PCI-DSS": [
        "Cardholder data handling",
        "Security requirements",
        "Compliance attestation",
        "Breach procedures",
        "Annual assessment",
    ],
    "CCPA": [
        "Service provider certification",
        "Sale of data prohibition",
        "Consumer rights support",
        "Data deletion requirements",
    ],
    "ISO27001": [
        "ISMS requirements",
        "Certification maintenance",
        "Security incident procedures",
        "Audit/assessment rights",
    ],
    "FEDRAMP": [
        "FedRAMP authorization status",
        "Continuous monitoring",
        "Incident response (US-CERT)",
        "Data residency requirements",
        "Personnel security",
    ],
}

CLAUSE_TYPES = list(MSA_CLAUSE_CATEGORIES.keys())
COMPLIANCE_FRAMEWORKS = list(COMPLIANCE_REQUIREMENTS.keys())
SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}
