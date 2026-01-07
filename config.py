"""
Configuration file for the PDF processing system
"""

# Keywords for region classification - stricter patterns
REGION_KEYWORDS = {
    "tibial plateau": [
        r"tibial\s+plateau", r"plateau\s+tibial", r"meseta\s+tibial", 
        r"platillos\s+tibiales", r"TP\b", r"PL\b"
    ],
    "pelvis": [
        r"pelvis", r"pelvic", r"acetabular", r"acetabulum", 
        r"iliac", r"pubic", r"sacral", r"sacroiliac"
    ],
    "radius": [
        r"distal\s+radius", r"proximal\s+radius", r"radial\s+fracture",
        r"colles", r"smith", r"barton"
    ]
}

# Better section patterns
SECTION_PATTERNS = {
    "abstract": [
        r"^\s*Abstract\s*$", r"^\s*ABSTRACT\s*$", r"^\s*Summary\s*$",
        r"^\s*\d+\.\s*Abstract", r"^\s*Résumé\s*$", r"^\s*Resumen\s*$"
    ],
    "conclusion": [
        r"^\s*Conclusion(s?)\s*$", r"^\s*CONCLUSION(S?)\s*$",
        r"^\s*Concluding\s+remarks\s*$", r"^\s*Summary\s+and\s+conclusions\s*$"
    ]
}

# Common fracture types in orthopedic literature
FRACTURE_TYPES = [
    "Schatzker type I", "Schatzker type II", "Schatzker type III",
    "Schatzker type IV", "Schatzker type V", "Schatzker type VI",
    "posterolateral depression fracture", "posterolateral tibial plateau fracture",
    "bicondylar fracture", "unicondylar fracture", "depression fracture",
    "split fracture", "comminuted fracture", "open fracture", "closed fracture"
]