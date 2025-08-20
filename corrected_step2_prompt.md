{
  "parser_settings": {
    "version": "omni.2.1",
    "file_format_type": "edi"
  },
  "file_declaration": {
    "element_delimiter": "*",
    "segment_delimiter": "\n",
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
                  { "name": "ST" },
                  { 
                    "name": "B10",
                    "elements": [
                      { "name": "shipmentIdentificationNumber", "index": 2 }
                    ]
                  },
                  { "name": "L11" },
                  { "name": "L11" },
                  { "name": "N1" },
                  { "name": "N1" },
                  { "name": "N3" },
                  {
                    "name": "N4",
                    "elements": [
                      { "name": "cityName", "index": 1 },
                      { "name": "provinceCode", "index": 2 },
                      { "name": "postalCode", "index": 3 },
                      { "name": "countryCode", "index": 4 }
                    ]
                  },
                  { "name": "LX" },
                  {
                    "name": "AT7",
                    "elements": [
                      { "name": "shipmentStatusCode", "index": 1 },
                      { "name": "shipmentStatusReasonCode", "index": 2 },
                      { "name": "date", "index": 5 },
                      { "name": "time", "index": 6 },
                      { "name": "timeCode", "index": 7 }
                    ]
                  },
                  {
                    "name": "MS1",
                    "elements": [
                      { "name": "cityName", "index": 1 },
                      { "name": "provinceCode", "index": 2 },
                      { "name": "countryCode", "index": 3 }
                    ]
                  },
                  { "name": "L11", "min": 0 },
                  {
                    "name": "AT8",
                    "elements": [
                      { "name": "weightUOM", "index": 2 },
                      { "name": "weight", "index": 3 }
                    ]
                  },
                  { "name": "SE" }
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
        "tracking_number": {
          "xpath": "B10/shipmentIdentificationNumber"
        },
        "weight": {
          "xpath": "AT8/weight",
          "type": "float"
        },
        "weight_uom": {
          "custom_func": {
            "name": "javascript",
            "args": [
              { "const": "uom=='K'?'KG':'LBS'" },
              { "const": "uom" },
              { "xpath": "AT8/weightUOM" }
            ]
          }
        },
        "dest": {
          "object": {
            "city": {
              "xpath": "N4/cityName"
            },
            "state": {
              "xpath": "N4/provinceCode"
            },
            "country": {
              "xpath": "N4/countryCode"
            },
            "zip": {
              "xpath": "N4/postalCode"
            }
          }
        },
        "events": {
          "array": [
            {
              "object": {
                "date": {
                  "custom_func": {
                    "name": "dateTimeToRFC3339",
                    "args": [
                      {
                        "custom_func": {
                          "name": "concat",
                          "args": [
                            { "xpath": "AT7/date" },
                            { "xpath": "AT7/time" }
                          ]
                        }
                      },
                      { "const": "" }
                    ]
                  }
                },
                "status": {
                  "xpath": "AT7/shipmentStatusCode"
                },
                "location": {
                  "object": {
                    "city": {
                      "xpath": "MS1/cityName"
                    },
                    "state": {
                      "xpath": "MS1/provinceCode"
                    },
                    "country": {
                      "xpath": "MS1/countryCode"
                    }
                  }
                }
              }
            }
          ]
        }
      }
    }
  }
}