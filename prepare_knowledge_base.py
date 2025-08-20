#!/usr/bin/env python3
"""
Prepare comprehensive knowledge base for Bedrock AI Agent
Combines all Omniparser documentation, examples, and error patterns
"""

import os
import json
import glob
from pathlib import Path

def collect_documentation():
    """Collect all Omniparser documentation files"""
    knowledge_base = {
        "omniparser_docs": {},
        "working_schemas": {},
        "error_patterns": [],
        "edi_specifications": {}
    }
    
    # 1. Collect all documentation files
    doc_dir = Path("doc")
    if doc_dir.exists():
        for doc_file in doc_dir.glob("*.md"):
            print(f"Loading documentation: {doc_file}")
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    knowledge_base["omniparser_docs"][doc_file.stem] = f.read()
            except Exception as e:
                print(f"Error reading {doc_file}: {e}")
    
    # 2. Collect working schema examples
    schema_pattern = "extensions/omniv21/samples/edi/*.schema.json"
    for schema_file in glob.glob(schema_pattern):
        print(f"Loading schema example: {schema_file}")
        try:
            with open(schema_file, 'r') as f:
                schema_name = Path(schema_file).stem
                knowledge_base["working_schemas"][schema_name] = json.load(f)
        except Exception as e:
            print(f"Error reading {schema_file}: {e}")
    
    # 3. Collect sample EDI inputs
    input_pattern = "extensions/omniv21/samples/edi/*.input.txt"
    for input_file in glob.glob(input_pattern):
        print(f"Loading EDI sample: {input_file}")
        try:
            with open(input_file, 'r') as f:
                input_name = Path(input_file).stem
                knowledge_base["edi_samples"] = knowledge_base.get("edi_samples", {})
                knowledge_base["edi_samples"][input_name] = f.read()
        except Exception as e:
            print(f"Error reading {input_file}: {e}")
    
    # 4. Initialize error patterns database
    knowledge_base["error_patterns"] = [
        {
            "error_message": "missing segment/segment_group with 'is_target' = true",
            "error_type": "schema_validation",
            "fix_pattern": "Add 'is_target': true to the main segment_group that should be extracted",
            "success_rate": 0.95,
            "fix_example": {
                "before": '"name": "shipmentInfo", "type": "segment_group"',
                "after": '"name": "shipmentInfo", "type": "segment_group", "is_target": true'
            }
        },
        {
            "error_message": "Additional property .* is not allowed",
            "error_type": "schema_validation", 
            "fix_pattern": "Wrap all transform fields in proper Omniparser syntax with xpath",
            "success_rate": 0.90,
            "fix_example": {
                "before": '"tracking_number": "B10/shipmentId"',
                "after": '"tracking_number": {"xpath": "B10/shipmentId"}'
            }
        },
        {
            "error_message": "Invalid type. Expected: object, given: array",
            "error_type": "schema_validation",
            "fix_pattern": "Use correct array syntax: {'array': [{'object': {...}}]}",
            "success_rate": 0.85,
            "fix_example": {
                "before": '"events": [{"date": "..."}]',
                "after": '"events": {"array": [{"object": {"date": {"xpath": "..."}}}]}'
            }
        },
        {
            "error_message": "panic: reflect: Call with too few input arguments",
            "error_type": "runtime_error",
            "fix_pattern": "Simplify custom functions, remove complex nested calls",
            "success_rate": 0.87,
            "fix_example": {
                "before": "Complex nested custom_func with multiple args",
                "after": "Simple xpath expression or basic custom function"
            }
        },
        {
            "error_message": "element index .* out of bounds",
            "error_type": "runtime_error", 
            "fix_pattern": "Verify element positions against actual EDI structure",
            "success_rate": 0.80,
            "fix_example": {
                "before": '"name": "shipmentId", "index": 1',
                "after": '"name": "shipmentId", "index": 2'
            }
        },
        {
            "error_message": "segment .* not found",
            "error_type": "runtime_error",
            "fix_pattern": "Check segment hierarchy and min/max constraints", 
            "success_rate": 0.75,
            "fix_example": {
                "before": 'Missing segment in hierarchy or wrong min/max',
                "after": 'Add segment to hierarchy with proper min: 0 if optional'
            }
        }
    ]
    
    # 5. Add EDI specifications reference
    knowledge_base["edi_specifications"] = {
        "214": {
            "name": "Transportation Carrier Shipment Status Message",
            "purpose": "Convey shipment status information",
            "key_segments": {
                "B10": "Beginning segment with shipment ID",
                "N1": "Party identification (SF=Shipper, ST=Ship To)",
                "N4": "Geographic location (city, state, zip, country)",
                "AT7": "Shipment status with date/time",
                "MS1": "Event location information"
            }
        },
        "204": {
            "name": "Motor Carrier Load Tender",
            "purpose": "Tender a load to a carrier",
            "key_segments": {
                "B2": "Beginning segment",
                "S5": "Stop-off details",
                "N1": "Party identification",
                "G62": "Date/time references"
            }
        },
        "210": {
            "name": "Motor Carrier Freight Details and Invoice", 
            "purpose": "Convey freight billing information",
            "key_segments": {
                "B3": "Beginning segment",
                "L1": "Line item details",
                "L7": "Tariff reference"
            }
        }
    }
    
    return knowledge_base

def save_knowledge_base(knowledge_base, output_file="knowledge_base.json"):
    """Save the complete knowledge base to JSON file"""
    print(f"Saving knowledge base to {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(knowledge_base, f, indent=2, ensure_ascii=False)
    
    # Also create a summary
    summary = {
        "documentation_files": len(knowledge_base["omniparser_docs"]),
        "working_schemas": len(knowledge_base["working_schemas"]),
        "error_patterns": len(knowledge_base["error_patterns"]),
        "edi_samples": len(knowledge_base.get("edi_samples", {})),
        "total_size_mb": round(len(json.dumps(knowledge_base)) / 1024 / 1024, 2)
    }
    
    with open("knowledge_base_summary.json", 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    
    print(f"Knowledge Base Summary: {summary}")

def create_bedrock_prompt_templates():
    """Create prompt templates for Bedrock agents"""
    
    templates = {
        "schema_generator_prompt": """
You are an expert Omniparser schema generator. Your job is to create working EDI schemas.

KNOWLEDGE BASE:
{knowledge_base}

TASK: Generate a complete Omniparser schema for this EDI file.

EDI INPUT:
{edi_content}

PREVIOUS ERRORS (if any):
{previous_errors}

REQUIREMENTS:
1. Create complete JSON schema with parser_settings, file_declaration, transform_declarations
2. Use proper Omniparser syntax exactly as shown in working examples
3. If there were previous errors, fix them using the error patterns database
4. Generate business-friendly JSON output
5. Follow EDI specification patterns for this document type

GENERATE COMPLETE SCHEMA:
""",
        
        "error_analyzer_prompt": """
You are an expert at analyzing Omniparser errors and generating fixes.

KNOWLEDGE BASE:
{knowledge_base}

ERROR MESSAGE:
{error_message}

CURRENT SCHEMA:
{current_schema}

TASK: Analyze this error and provide specific fixes.

1. Identify error type (schema_validation, runtime_error, xpath_error)
2. Find matching pattern in error_patterns database
3. Generate specific fix for this schema
4. Provide exact JSON changes needed

PROVIDE DETAILED FIX:
""",
        
        "validation_agent_prompt": """
You are a validation agent that tests Omniparser schemas.

TASK: Test this schema and capture any errors.

SCHEMA:
{schema}

EDI INPUT:
{edi_content}

SIMULATE COMMAND: ./cli.ps1 transform -i input.edi -s schema.json

EXPECTED BEHAVIOR:
1. If successful: return {"success": true, "output": "JSON result"}
2. If error: return {"success": false, "error": "error message", "error_type": "category"}

VALIDATE AND RESPOND:
"""
    }
    
    with open("bedrock_prompt_templates.json", 'w', encoding='utf-8') as f:
        json.dump(templates, f, indent=2)
    
    print("Created Bedrock prompt templates")

if __name__ == "__main__":
    print("Preparing comprehensive knowledge base for Bedrock AI Agent...")
    
    # Collect all knowledge
    kb = collect_documentation()
    
    # Save knowledge base
    save_knowledge_base(kb)
    
    # Create prompt templates
    create_bedrock_prompt_templates()
    
    print("\nKnowledge base preparation complete!")
    print("Files created:")
    print("- knowledge_base.json (complete knowledge)")
    print("- knowledge_base_summary.json (statistics)")
    print("- bedrock_prompt_templates.json (agent prompts)")
    print("\nReady for Bedrock agent deployment!")