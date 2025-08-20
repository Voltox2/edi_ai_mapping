#!/usr/bin/env python3
"""
Create minimal, optimized knowledge base for Bedrock AI Agent
Focus only on EDI-specific content to reduce token usage
"""

import os
import json
import glob
from pathlib import Path

def extract_key_sections(content, file_type):
    """Extract only the most important sections from documentation"""
    
    if file_type == "edi_in_depth":
        # Keep only essential EDI parsing info
        key_sections = []
        lines = content.split('\n')
        
        # Extract key patterns
        capturing = False
        current_section = []
        
        for line in lines:
            # Start capturing important sections
            if any(keyword in line.lower() for keyword in [
                'file_declaration', 'segment_declarations', 'elements', 
                'transform_declarations', 'xpath', 'is_target', 'min:', 'max:'
            ]):
                capturing = True
                current_section = [line]
            elif capturing:
                current_section.append(line)
                # Stop at next major section or after code block
                if line.startswith('##') and len(current_section) > 10:
                    key_sections.extend(current_section)
                    capturing = False
                    current_section = []
        
        return '\n'.join(key_sections)
    
    elif file_type == "transforms":
        # Keep only XPath and custom function examples
        lines = content.split('\n')
        key_lines = []
        for line in lines:
            if any(keyword in line.lower() for keyword in [
                'xpath', 'custom_func', 'javascript', 'array', 'object', 'template'
            ]):
                key_lines.append(line)
        return '\n'.join(key_lines)
    
    elif file_type == "customfuncs":
        # Keep only function reference
        lines = content.split('\n')
        key_lines = []
        for line in lines:
            if '`' in line or 'function' in line.lower():
                key_lines.append(line)
        return '\n'.join(key_lines)
    
    else:
        # For other docs, keep only first 100 lines
        return '\n'.join(content.split('\n')[:100])

def create_minimal_knowledge_base():
    """Create optimized knowledge base focused on EDI"""
    
    knowledge_base = {
        "core_concepts": {
            "omniparser_schema_structure": {
                "parser_settings": {
                    "version": "omni.2.1",
                    "file_format_type": "edi"
                },
                "file_declaration": "Defines EDI structure: delimiters, segment hierarchy, elements",
                "transform_declarations": "Defines output JSON structure using XPath"
            },
            "key_requirements": [
                "Must have exactly one segment/segment_group with 'is_target': true",
                "All transform fields must use {'xpath': '...'} syntax", 
                "Arrays must use {'array': [{'object': {...}}]} syntax",
                "Elements need proper index numbers (1-based)",
                "Segment hierarchy must match actual EDI structure"
            ]
        },
        
        "edi_essentials": {},
        "working_schemas": {},
        "error_patterns": [],
        "schema_templates": {}
    }
    
    # 1. Extract minimal EDI documentation
    edi_doc_file = "doc/edi_in_depth.md"
    if os.path.exists(edi_doc_file):
        with open(edi_doc_file, 'r', encoding='utf-8') as f:
            content = f.read()
            knowledge_base["edi_essentials"]["core_concepts"] = extract_key_sections(content, "edi_in_depth")
    
    # 2. Load working schemas (keep these complete as they're reference patterns)
    schema_files = [
        "extensions/omniv21/samples/edi/1_canadapost_edi_214.schema.json",
        "extensions/omniv21/samples/edi/2_ups_edi_210.schema.json"
    ]
    
    for schema_file in schema_files:
        if os.path.exists(schema_file):
            with open(schema_file, 'r') as f:
                schema_name = Path(schema_file).stem
                knowledge_base["working_schemas"][schema_name] = json.load(f)
    
    # 3. Critical error patterns (reduced set)
    knowledge_base["error_patterns"] = [
        {
            "error_regex": "missing segment/segment_group with 'is_target' = true",
            "fix": "Add '\"is_target\": true' to main segment_group",
            "example": "\"name\": \"shipmentInfo\", \"type\": \"segment_group\", \"is_target\": true"
        },
        {
            "error_regex": "Additional property .* is not allowed", 
            "fix": "Wrap field in proper syntax: {\"xpath\": \"SegmentName/elementName\"}",
            "example": "\"tracking_number\": {\"xpath\": \"B10/shipmentIdentificationNumber\"}"
        },
        {
            "error_regex": "Invalid type.*Expected: object.*given: array",
            "fix": "Use array syntax: {\"array\": [{\"object\": {fields}}]}",
            "example": "\"events\": {\"array\": [{\"object\": {\"date\": {\"xpath\": \"AT7/date\"}}}]}"
        },
        {
            "error_regex": "panic: reflect.*too few input arguments",
            "fix": "Simplify custom functions or use basic xpath",
            "example": "Replace complex custom_func with simple {\"xpath\": \"...\"}"
        },
        {
            "error_regex": "element index.*out of bounds",
            "fix": "Check actual EDI structure for correct element positions",
            "example": "Verify if element is at index 1, 2, or 3 in actual segment"
        }
    ]
    
    # 4. Schema templates for common EDI types  
    knowledge_base["schema_templates"] = {
        "edi_214_template": {
            "file_declaration_pattern": {
                "element_delimiter": "*",
                "segment_delimiter": "\\n",
                "segment_declarations": [
                    {
                        "name": "ISA",
                        "child_segments": [
                            {
                                "name": "GS", 
                                "child_segments": [
                                    {
                                        "name": "shipmentInfo",
                                        "type": "segment_group",
                                        "min": 0,
                                        "max": -1, 
                                        "is_target": True,
                                        "child_segments": [
                                            {"name": "ST"},
                                            {"name": "B10", "elements": [{"name": "shipmentIdentificationNumber", "index": 2}]},
                                            {"name": "N4", "elements": [{"name": "cityName", "index": 1}, {"name": "provinceCode", "index": 2}]},
                                            {"name": "AT7", "elements": [{"name": "date", "index": 5}, {"name": "time", "index": 6}]},
                                            {"name": "SE"}
                                        ]
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            "transform_pattern": {
                "FINAL_OUTPUT": {
                    "object": {
                        "tracking_number": {"xpath": "B10/shipmentIdentificationNumber"},
                        "dest": {"object": {"city": {"xpath": "N4/cityName"}}},
                        "events": {"array": [{"object": {"date": {"xpath": "AT7/date"}}}]}
                    }
                }
            }
        }
    }
    
    # 5. Common EDI segment meanings (business context)
    knowledge_base["edi_segments"] = {
        "214": {
            "B10": "Shipment identification - element 2 is tracking number",
            "N1": "Party identification - SF=Shipper, ST=Ship To",
            "N4": "Geographic location - city(1), state(2), zip(3), country(4)",
            "AT7": "Status with date/time - status(1), date(5), time(6)",
            "MS1": "Event location - city(1), state(2), country(3)"
        },
        "210": {
            "B3": "Invoice header - invoice number in element 2",
            "L1": "Line items",
            "N1": "Party identification"
        },
        "204": {
            "B2": "Load tender header",
            "S5": "Stop details", 
            "N1": "Party identification"
        }
    }
    
    return knowledge_base

def save_minimal_kb(kb):
    """Save optimized knowledge base"""
    with open("minimal_knowledge_base.json", 'w', encoding='utf-8') as f:
        json.dump(kb, f, indent=2)
    
    # Calculate size reduction
    original_size = os.path.getsize("knowledge_base.json") if os.path.exists("knowledge_base.json") else 0
    minimal_size = os.path.getsize("minimal_knowledge_base.json")
    
    summary = {
        "original_size_kb": round(original_size / 1024, 2),
        "minimal_size_kb": round(minimal_size / 1024, 2),
        "reduction_percent": round((1 - minimal_size/original_size) * 100, 2) if original_size > 0 else 0,
        "components": {
            "working_schemas": len(kb["working_schemas"]),
            "error_patterns": len(kb["error_patterns"]), 
            "schema_templates": len(kb["schema_templates"]),
            "edi_segments": len(kb["edi_segments"])
        }
    }
    
    with open("minimal_kb_summary.json", 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    
    print(f"Created minimal knowledge base:")
    print(f"- Original: {summary['original_size_kb']} KB")
    print(f"- Minimal: {summary['minimal_size_kb']} KB") 
    print(f"- Reduction: {summary['reduction_percent']}%")
    print(f"- Components: {summary['components']}")

def create_optimized_bedrock_prompts():
    """Create streamlined prompts for Bedrock"""
    
    prompts = {
        "recursive_schema_generator": """
You are an EDI schema generator that creates working Omniparser schemas and auto-fixes errors.

KNOWLEDGE: {minimal_knowledge_base}

TASK: Generate schema for EDI file, test it, and fix any errors automatically.

EDI INPUT:
{edi_content}

PREVIOUS ERRORS: {previous_errors}

PROCESS:
1. Analyze EDI structure (segments, hierarchy, elements)
2. Generate complete Omniparser schema 
3. If errors provided, apply fixes from error_patterns
4. Use working_schemas as reference patterns
5. Follow schema_templates for structure

CRITICAL REQUIREMENTS:
- Must have "is_target": true on main segment_group
- All fields: {"xpath": "SegmentName/elementName"} syntax
- Arrays: {"array": [{"object": {...}}]} syntax  
- Verify element indices against actual EDI structure

GENERATE COMPLETE WORKING SCHEMA:
""",
        
        "error_fixer": """
You are an expert at fixing Omniparser schema errors.

ERROR: {error_message}
SCHEMA: {current_schema}
KNOWLEDGE: {error_patterns}

TASK: Apply specific fix for this error type.

1. Match error to pattern in error_patterns
2. Generate exact JSON fix
3. Return corrected schema section

PROVIDE FIX:
"""
    }
    
    with open("optimized_bedrock_prompts.json", 'w', encoding='utf-8') as f:
        json.dump(prompts, f, indent=2)
    
    print("Created optimized Bedrock prompts")

if __name__ == "__main__":
    print("Creating minimal, optimized knowledge base...")
    
    kb = create_minimal_knowledge_base()
    save_minimal_kb(kb)
    create_optimized_bedrock_prompts()
    
    print("\nOptimized knowledge base ready for Bedrock deployment!")