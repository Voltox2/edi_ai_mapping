# Step-by-Step EDI to JSON Workflow

## Overview
This workflow takes you from raw EDI file to working JSON output using LLM-generated Omniparser schemas.

## File Organization
Create this folder structure:
```
D:\data analytics\New folder\omniparser\
├── edi_files\          # Input EDI files
├── analyses\           # Step 1 outputs  
├── schemas\           # Step 2 outputs
├── outputs\           # Step 3 outputs
└── tests\             # Step 4 outputs
```

---

## STEP 1: EDI Structure Analysis

### 1.1 Prepare Your EDI File
```powershell
# Create working directories
mkdir edi_files, analyses, schemas, outputs, tests

# Copy your EDI file to the working directory
copy "extensions\omniv21\samples\edi\1_canadapost_edi_214.input.txt" "edi_files\sample_214.edi"

# View the EDI content
Get-Content "edi_files\sample_214.edi"
```

### 1.2 LLM Analysis Prompt
**Copy this prompt to AWS playground:**

```
I need you to analyze this EDI file and extract its structural information for creating an Omniparser schema.

**EDI File Content:**
[PASTE YOUR EDI CONTENT HERE - Copy from edi_files\sample_214.edi]

**Analysis Required:**

1. **File Format Detection:**
   - EDI type (204, 210, 214, 834, 850, etc.)
   - Version (4010, 5010, etc.)
   - Delimiters: segment_delimiter, element_delimiter, component_delimiter

2. **Segment Hierarchy Analysis:**
   - List all unique segments in order of appearance
   - Identify parent-child relationships
   - Determine which segments repeat (loops)
   - Find segment groups (virtual groupings)
   - Identify the target segment/group for data extraction

3. **Element Analysis:**
   - For each important segment, list element positions and their business meaning
   - Identify data types (string, int, float, date)
   - Note any conditional logic (qualifiers, codes)

4. **Business Context:**
   - What does this EDI document represent? (invoice, shipment status, order, etc.)
   - Key business data to extract (tracking numbers, addresses, dates, amounts)
   - Any industry-specific patterns or requirements

**Output Format:**
Provide a structured analysis in this exact JSON format:

{
  "edi_type": "214",
  "version": "4010", 
  "delimiters": {
    "segment_delimiter": "\\n",
    "element_delimiter": "*",
    "component_delimiter": ">"
  },
  "business_purpose": "Transportation Carrier Shipment Status Message",
  "segment_hierarchy": [
    {
      "name": "ISA",
      "description": "Interchange Control Header",
      "children": ["GS"]
    }
  ],
  "key_segments": [
    {
      "name": "B10",
      "description": "Beginning Segment", 
      "elements": [
        {"index": 2, "name": "shipmentId", "type": "string", "description": "Shipment Identification Number"}
      ]
    }
  ],
  "target_data": [
    "tracking_number",
    "destination_address",
    "shipment_events"
  ]
}
```

### 1.3 Save Analysis Results
```powershell
# Save the LLM output to a file
# Create file: analyses\sample_214_analysis.json
# Paste the JSON response from the LLM
```

---

## STEP 2: Generate Omniparser Schema

### 2.1 Schema Generation Prompt
**Copy this prompt to AWS playground:**

```
Based on this EDI analysis, create a complete Omniparser JSON schema.

**EDI Analysis:**
[PASTE CONTENT FROM: analyses\sample_214_analysis.json]

**Schema Requirements:**

1. **Complete Structure:** Include all three sections:
   - parser_settings
   - file_declaration  
   - transform_declarations

2. **Correct Hierarchy:** Build proper segment_declarations that match EDI structure:
   - ISA → GS → [repeating shipment groups] → GE → IEA
   - Each shipment: ST → B10 → L11 → N1 → N3 → N4 → LX → AT7 → MS1 → AT8 → SE

3. **Important Corrections:**
   - Create a "shipmentInfo" segment_group that repeats (min: 0, max: -1, is_target: true)
   - B10 shipment ID is in element position 2
   - AT7 date is position 5, time is position 6

4. **Business-Friendly Output:** Generate meaningful JSON with:
   - tracking_number
   - destination address (city, state, zip, country)
   - shipment events with dates and locations
   - weight information

**Reference Template:**
Use this structure as your starting point:

{
  "parser_settings": {
    "version": "omni.2.1",
    "file_format_type": "edi"
  },
  "file_declaration": {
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
                "is_target": true,
                "child_segments": [
                  // Add all segments here with proper element definitions
                ]
              }
            ]
          },
          { "name": "GE" }
        ]
      },
      { "name": "IEA" }
    ]
  },
  "transform_declarations": {
    "FINAL_OUTPUT": {
      "object": {
        // Add meaningful business fields here
      }
    }
  }
}

Generate the complete Omniparser schema now.
```

### 2.2 Save Schema Results
```powershell
# Save the LLM output to a file
# Create file: schemas\sample_214_schema.json
# Paste the complete JSON schema from the LLM
```

---

## STEP 3: Test the Schema

### 3.1 Test Transformation
```powershell
# Test the generated schema
.\cli.ps1 transform -i "edi_files\sample_214.edi" -s "schemas\sample_214_schema.json" > "outputs\sample_214_output.json"

# Check if it worked
Get-Content "outputs\sample_214_output.json"
```

### 3.2 If There Are Errors
```powershell
# Run without output redirect to see error messages
.\cli.ps1 transform -i "edi_files\sample_214.edi" -s "schemas\sample_214_schema.json"

# Common issues and fixes:
# 1. JSON syntax error - validate schema JSON
# 2. Element index out of bounds - check element positions
# 3. Segment not found - verify segment hierarchy
# 4. XPath error - check transform_declarations paths
```

---

## STEP 4: Refine Output Format (Optional)

### 4.1 Custom Output Format Prompt
**If you want to customize the JSON output structure:**

```
I have a working Omniparser schema, but I want to customize the output format.

**Current Schema Transform Section:**
[PASTE transform_declarations section from: schemas\sample_214_schema.json]

**Current Output:**
[PASTE content from: outputs\sample_214_output.json]

**Desired Changes:**
Choose one or specify custom requirements:

A) **Flat CSV-Ready Structure:**
   Convert nested JSON to flat structure with columns: tracking_number, shipper_name, shipper_city, consignee_name, consignee_city, event_date, event_status

B) **Business Report Format:**
   Create executive summary with: shipment_summary, party_details, event_timeline, performance_metrics

C) **Database Insert Format:**
   Normalize into separate objects for: shipments, parties, events, addresses

**Generate the updated transform_declarations section only.**
```

### 4.2 Update Schema and Retest
```powershell
# Update schemas\sample_214_schema.json with new transform_declarations
# Test again
.\cli.ps1 transform -i "edi_files\sample_214.edi" -s "schemas\sample_214_schema.json" > "outputs\sample_214_final.json"

# View final results
Get-Content "outputs\sample_214_final.json"
```

---

## STEP 5: Validation and Documentation

### 5.1 Create Test Documentation
```powershell
# Document your successful workflow
# Create file: tests\sample_214_test_report.md

echo "# EDI 214 Processing Test Report
## Input File: edi_files\sample_214.edi
## Schema: schemas\sample_214_schema.json  
## Output: outputs\sample_214_final.json
## Status: SUCCESS/FAILED
## Notes: [Add any observations]
" > "tests\sample_214_test_report.md"
```

### 5.2 File Checklist
Verify you have these files:
```
✓ edi_files\sample_214.edi              # Original EDI input
✓ analyses\sample_214_analysis.json     # Step 1 LLM analysis
✓ schemas\sample_214_schema.json        # Step 2 LLM schema  
✓ outputs\sample_214_output.json        # Step 3 transformation result
✓ tests\sample_214_test_report.md       # Step 5 documentation
```

---

## Quick Reference Commands

### Test Any EDI File
```powershell
# 1. Copy EDI file to edi_files\
# 2. Use Step 1 prompt with file content
# 3. Save analysis to analyses\[filename]_analysis.json
# 4. Use Step 2 prompt with analysis
# 5. Save schema to schemas\[filename]_schema.json
# 6. Test: .\cli.ps1 transform -i "edi_files\[filename].edi" -s "schemas\[filename]_schema.json"
```

### Debug Failed Transformations
```powershell
# Check schema syntax
Get-Content "schemas\[filename]_schema.json" | ConvertFrom-Json

# Validate with web playground
.\cli.ps1 server
# Then test in browser at http://localhost:8080

# Check EDI structure manually  
Get-Content "edi_files\[filename].edi" | Select-String "^\w\w\w\*"
```

### Scale to Multiple Files
```powershell
# Process multiple EDI files of same type
Get-ChildItem "edi_files\*.edi" | ForEach-Object {
    $name = $_.BaseName
    .\cli.ps1 transform -i $_.FullName -s "schemas\template_schema.json" > "outputs\$name_output.json"
}
```