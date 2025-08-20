# LLM Prompts for EDI Schema Generation

This document contains comprehensive prompts for using LLMs to generate Omniparser schemas from EDI files.

## Step 1: EDI Structure Analysis

### Prompt Template: EDI Analysis
```
I need you to analyze this EDI file and extract its structural information for creating an Omniparser schema.

**EDI File Content:**
```
[PASTE YOUR EDI CONTENT HERE]
```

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
Provide a structured analysis in this format:

```json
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
```

## Step 2: Omniparser Schema Generation

### Prompt Template: Schema Generation
```
Based on this EDI analysis, create a complete Omniparser JSON schema.

**EDI Analysis:**
[PASTE THE ANALYSIS FROM STEP 1]

**Reference Examples:**
Use these working Omniparser patterns as reference:

**Canada Post EDI 214 Schema Pattern:**
```json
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
                "name": "scanInfo", 
                "type": "segment_group", 
                "min": 0, 
                "max": -1, 
                "is_target": true,
                "child_segments": [
                  { "name": "ST" },
                  { 
                    "name": "B10", 
                    "elements": [
                      { "name": "shipmentIdentificationNumber", "index": 2 }
                    ]
                  }
                ]
              }
            ]
          }
        ]
      }
    ]
  },
  "transform_declarations": {
    "FINAL_OUTPUT": {
      "object": {
        "tracking_number": { "xpath": "B10/shipmentIdentificationNumber" },
        "dest": {
          "object": {
            "city": { "xpath": "N4/cityName" },
            "state": { "xpath": "N4/provinceCode" }
          }
        }
      }
    }
  }
}
```

**Requirements for Generated Schema:**

1. **Complete Structure:** Include all three sections (parser_settings, file_declaration, transform_declarations)

2. **Proper Hierarchy:** Build segment_declarations that match the EDI structure

3. **Element Extraction:** Define elements with proper index numbers for data extraction

4. **Meaningful Output:** Create transform_declarations that produce business-friendly JSON

5. **XPath Expressions:** Use proper XPath queries for data extraction

6. **Conditional Logic:** Handle qualifiers and conditional mappings where needed

7. **Data Types:** Apply appropriate type conversions (string, int, float, date)

**Business Logic Patterns to Include:**
- Address standardization (N3/N4 segments)
- Date/time formatting 
- Reference ID extraction with qualifiers (N9 segments)
- Conditional segment selection
- Array handling for repeating segments

**Generate the complete Omniparser schema now:**
```

## Step 3: Output Format Customization

### Prompt Template: Custom Output Formats
```
I have a working Omniparser schema that transforms EDI to JSON. Now I need to customize the output format.

**Current Schema Transform Section:**
[PASTE YOUR transform_declarations SECTION]

**Desired Output Format:** [Choose One]

**Option A - Flat CSV Structure:**
Convert the nested JSON to a flat structure suitable for CSV export with these columns:
- document_type
- tracking_number  
- shipper_name
- shipper_city
- shipper_state
- consignee_name
- consignee_city
- consignee_state
- event_date
- event_location
- event_status

**Option B - Business Report Format:**
Create a structured business report format like:
```json
{
  "shipment_summary": {
    "tracking_number": "",
    "status": "",
    "origin": "",
    "destination": ""
  },
  "parties": [
    {
      "role": "shipper|consignee",
      "name": "",
      "address": ""
    }
  ],
  "events": [
    {
      "timestamp": "",
      "location": "", 
      "status": "",
      "description": ""
    }
  ]
}
```

**Option C - Database Insert Format:**
Structure for direct database insertion with normalized tables:
- shipments table
- parties table  
- events table
- addresses table

**Requirements:**
1. Modify the transform_declarations to match the desired output format
2. Use appropriate custom functions for data formatting
3. Handle null/empty values gracefully
4. Apply data validation and type conversion
5. Use templates for reusable patterns

**Generate the updated transform_declarations section:**
```

## Step 4: Schema Validation and Testing

### Prompt Template: Schema Validation
```
I need to validate and test this Omniparser schema before using it in production.

**Generated Schema:**
[PASTE YOUR COMPLETE SCHEMA]

**Sample EDI Input:**
[PASTE SAMPLE EDI CONTENT]

**Validation Tasks:**

1. **Schema Syntax Check:**
   - Verify JSON syntax is valid
   - Check all required sections are present
   - Validate XPath expressions
   - Confirm element index references

2. **Logic Verification:**
   - Do segment hierarchies match the actual EDI structure?
   - Are element indices correct for data extraction?
   - Will conditional logic work as expected?
   - Are data types appropriate?

3. **Expected Output Prediction:**
   Based on the schema and sample EDI input, what JSON output should be produced?

4. **Potential Issues:**
   - What could go wrong with this schema?
   - Are there edge cases to consider?
   - Any performance concerns?
   - Missing error handling?

5. **Improvement Suggestions:**
   - How can the schema be optimized?
   - What additional business logic might be useful?
   - Are there reusable templates that could be extracted?

**Provide:**
1. Validation results (pass/fail for each check)
2. Predicted JSON output for the sample EDI
3. List of potential issues and fixes
4. Improved schema version if needed
```

## Step 5: Complete Workflow Example

### Prompt Template: End-to-End Processing
```
I want to process this EDI file completely from raw input to final business output.

**Input EDI File:**
```
[PASTE COMPLETE EDI FILE]
```

**Processing Requirements:**
1. **Analysis Phase:**
   - Identify EDI type and structure
   - Extract business meaning
   - Determine output requirements

2. **Schema Generation Phase:**
   - Create complete Omniparser schema
   - Include proper business logic
   - Handle edge cases and validation

3. **Output Formatting Phase:**
   - Design final output structure for: [CSV/JSON/Database/Report]
   - Apply business rules and data validation
   - Format for end-user consumption

4. **Testing Phase:**
   - Validate schema syntax
   - Predict expected output
   - Identify potential issues

**Desired Final Output:** [Specify: Business report, CSV export, Database records, etc.]

**Execute the complete workflow:**
1. Analyze the EDI structure
2. Generate the Omniparser schema
3. Create the final output format
4. Validate and test the complete solution

**Deliverables:**
- Complete analysis report
- Working Omniparser schema
- Sample output data
- Validation report
- Usage instructions
```

## Specialized Prompts for Common EDI Types

### EDI 204 (Load Tender) Specific Prompt
```
Create an Omniparser schema for this EDI 204 Load Tender document.

**Focus Areas:**
- Equipment details (N7 segments)
- Stop information (S5 segments)  
- Commodity details (L5 segments)
- Party identification (N1 loops)
- Dates and times (G62 segments)

**Business Output Should Include:**
- Load tender details
- Pickup and delivery information
- Equipment requirements
- Commodity descriptions
- Rates and charges

[PASTE EDI 204 CONTENT]
```

### EDI 210 (Invoice) Specific Prompt  
```
Create an Omniparser schema for this EDI 210 Freight Invoice document.

**Focus Areas:**
- Invoice header (B3 segment)
- Line items (L1 segments)
- Charges and allowances (L7 segments)
- Party information (N1 loops)
- Payment terms (ITD segment)

**Business Output Should Include:**
- Invoice summary
- Line item details
- Charge breakdown
- Payment information
- Party details

[PASTE EDI 210 CONTENT]
```

## Usage Instructions

1. **Copy the appropriate prompt template**
2. **Replace [PASTE...] sections with your actual data**
3. **Paste into AWS playground chatbot**
4. **Save the generated schema/output**
5. **Test with Omniparser: `.\cli.ps1 transform -i input.edi -s generated_schema.json`**
6. **Iterate and refine as needed**

## Tips for Better Results

- **Be Specific:** Include exact EDI type, version, and business requirements
- **Provide Context:** Explain the business purpose and end-use case
- **Use Examples:** Reference working schemas when possible
- **Iterate:** Refine prompts based on initial results
- **Test Immediately:** Validate generated schemas with real EDI data