# Create sample dataset for LLM fine-tuning on log analysis
import json
import random

def generate_fine_tuning_dataset():
    """Generate a comprehensive dataset for fine-tuning LLM on log analysis"""
    
    # Categories of log analysis questions and responses
    log_analysis_patterns = [
        {
            "category": "Error Classification",
            "examples": [
                {
                    "prompt": "Classify the following log entry and identify the issue type: '2024-01-15 14:23:45.123 ERROR TRANSFORMER_T1 Temperature warning: 115.2 °C at transformer EVT_000045 OPERATOR_3'",
                    "completion": "**Issue Classification: CRITICAL TEMPERATURE ALERT**\n\n**Issue Type:** Equipment Overheating\n**Severity:** HIGH\n**Component:** TRANSFORMER_T1\n**Problem:** Transformer temperature has reached 115.2°C, which exceeds safe operating limits (typically 85-105°C)\n\n**Recommended Actions:**\n1. Immediate load reduction on transformer\n2. Check cooling system functionality\n3. Inspect for blocked air vents or failed cooling fans\n4. Consider temporary load transfer to backup transformer\n5. Schedule emergency maintenance inspection\n\n**Impact:** Potential transformer failure, service interruption to customers"
                },
                {
                    "prompt": "Analyze this SCADA log: '2024-01-15 09:15:22.456 CRITICAL RTU_002 Communication timeout with device RTU_002 EVT_000123 SYSTEM'",
                    "completion": "**Issue Classification: COMMUNICATION FAILURE**\n\n**Issue Type:** Network/Communication Loss\n**Severity:** CRITICAL\n**Component:** RTU_002 (Remote Terminal Unit)\n**Problem:** Complete loss of communication with RTU_002\n\n**Recommended Actions:**\n1. Check network connectivity and cables\n2. Verify RTU power supply status\n3. Test communication protocols and settings\n4. Restart communication services if needed\n5. Dispatch field technician for physical inspection\n\n**Impact:** Loss of monitoring and control capability for associated equipment, potential blind spots in system operation"
                }
            ]
        },
        {
            "category": "Pattern Analysis",
            "examples": [
                {
                    "prompt": "What pattern do you see in these logs and what does it indicate?\nLog 1: '2024-01-15 10:00:00 WARNING FEEDER_101 Load imbalance warning'\nLog 2: '2024-01-15 10:05:00 WARNING FEEDER_102 Load imbalance warning'\nLog 3: '2024-01-15 10:10:00 WARNING FEEDER_103 Load imbalance warning'",
                    "completion": "**Pattern Analysis: CASCADING LOAD IMBALANCE**\n\n**Identified Pattern:** Sequential load imbalance warnings across multiple feeders within 10-minute intervals\n**Pattern Type:** Cascading electrical disturbance\n\n**Root Cause Analysis:**\n- Likely indicates a major load change or generation loss upstream\n- Could be caused by large industrial customer disconnect\n- Possible generator trip or transmission line outage\n- System is automatically redistributing load causing temporary imbalances\n\n**Recommended Actions:**\n1. Check generation dispatch and transmission status\n2. Review recent large customer load changes\n3. Monitor voltage levels across all affected feeders\n4. Prepare for potential automatic load shedding\n5. Coordinate with transmission operator if needed"
                }
            ]
        },
        {
            "category": "Root Cause Analysis",
            "examples": [
                {
                    "prompt": "Perform root cause analysis on this sequence of logs:\n1. '2024-01-15 13:45:12 INFO UNIT_2 Generator output: 245.5 MW'\n2. '2024-01-15 13:45:45 WARNING UNIT_2 Turbine efficiency: 87.2%'\n3. '2024-01-15 13:46:30 ERROR UNIT_2 Steam pressure: 850.0 PSI'\n4. '2024-01-15 13:47:15 CRITICAL UNIT_2 Generator tripped offline'",
                    "completion": "**ROOT CAUSE ANALYSIS: GENERATOR UNIT_2 TRIP**\n\n**Event Sequence Analysis:**\n1. **13:45:12** - Normal operation at 245.5 MW output\n2. **13:45:45** - Efficiency dropped to 87.2% (below normal 90%+)\n3. **13:46:30** - Steam pressure dropped to 850 PSI (below normal 1000+ PSI)\n4. **13:47:15** - Unit protective systems tripped generator offline\n\n**Root Cause:** Steam system malfunction leading to low pressure\n**Primary Failure:** Likely steam valve malfunction, boiler issue, or feedwater system problem\n\n**Contributing Factors:**\n- Reduced steam pressure caused efficiency decline\n- Low pressure triggered protective relay systems\n- Automatic safety systems functioned correctly\n\n**Immediate Actions:**\n1. Secure unit and ensure personnel safety\n2. Check steam system components\n3. Inspect feedwater pumps and valves\n4. Coordinate with other units to maintain grid stability\n5. Estimate repair time and notify dispatch center"
                }
            ]
        },
        {
            "category": "Performance Monitoring",
            "examples": [
                {
                    "prompt": "Analyze the performance metrics in this log: '2024-01-15 16:20:33 INFO WIND_FARM_A Generator output: 125.8 MW EVT_000234 OP_7'",
                    "completion": "**PERFORMANCE ANALYSIS: WIND_FARM_A**\n\n**Current Performance Metrics:**\n- Power Output: 125.8 MW\n- Status: Normal operation (INFO level)\n- Operator: OP_7\n- Time: 16:20:33 (Peak demand period)\n\n**Performance Assessment:**\n- Output level suggests moderate wind conditions\n- Performance within expected range for wind generation\n- No efficiency or operational issues indicated\n\n**Monitoring Recommendations:**\n1. Compare with weather forecast data\n2. Track output trends over time\n3. Monitor for any wind speed correlation\n4. Check if output matches wind resource availability\n5. Verify proper grid integration and power quality\n\n**Optimization Opportunities:**\n- Monitor for maximum output during high wind periods\n- Track capacity factor trends\n- Assess maintenance scheduling impact"
                }
            ]
        },
        {
            "category": "Security Analysis",
            "examples": [
                {
                    "prompt": "Assess the security implications of this log: '2024-01-15 11:30:45 WARNING SUBSTATION_A Manual operator intervention required EVT_000456 OPERATOR_2'",
                    "completion": "**SECURITY ASSESSMENT: MANUAL INTERVENTION REQUIRED**\n\n**Security Risk Level:** MEDIUM\n**Event Type:** Manual Override/Intervention\n**Location:** SUBSTATION_A\n**Operator:** OPERATOR_2\n\n**Security Considerations:**\n1. **Authentication Verification:** Confirm OPERATOR_2 authorization level\n2. **Justification Required:** Document reason for manual intervention\n3. **Audit Trail:** Ensure all manual actions are logged and traceable\n4. **Dual Authorization:** Check if critical operations require second approval\n\n**Potential Security Concerns:**\n- Unauthorized access to control systems\n- Bypass of automatic safety systems\n- Potential for human error or malicious action\n\n**Recommended Security Actions:**\n1. Verify operator credentials and current access permissions\n2. Review security camera footage if available\n3. Document all manual actions taken\n4. Review procedures for manual interventions\n5. Consider implementing additional authorization layers"
                }
            ]
        },
        {
            "category": "Predictive Maintenance",
            "examples": [
                {
                    "prompt": "Based on this maintenance log, what preventive actions should be taken? '2024-01-15 08:15:20 INFO BREAKER_CB01 Equipment maintenance required EVT_000789 SYSTEM'",
                    "completion": "**PREDICTIVE MAINTENANCE ANALYSIS: BREAKER_CB01**\n\n**Current Status:** Maintenance Required (System Generated Alert)\n**Equipment Type:** Circuit Breaker CB01\n**Alert Level:** Informational (Scheduled maintenance)\n\n**Maintenance Recommendations:**\n1. **Immediate Actions:**\n   - Schedule maintenance window during low-load period\n   - Arrange backup switching configuration\n   - Notify operations center of planned outage\n\n2. **Maintenance Tasks:**\n   - Inspect contact wear and alignment\n   - Test operating mechanisms and timing\n   - Check insulation resistance\n   - Verify protective relay coordination\n   - Clean and lubricate operating mechanisms\n\n3. **Performance Trending:**\n   - Review operation counter readings\n   - Check fault current interruption history\n   - Analyze gas pressure trends (if SF6 breaker)\n\n**Risk Mitigation:**\n- Failure to maintain could result in protection system malfunction\n- Schedule before next peak demand season\n- Have spare parts available for replacement"
                }
            ]
        }
    ]
    
    # Generate the complete dataset
    dataset = []
    
    for category_data in log_analysis_patterns:
        category = category_data["category"]
        for example in category_data["examples"]:
            # Create training example
            training_item = {
                "category": category,
                "input": example["prompt"],
                "output": example["completion"],
                "metadata": {
                    "domain": "utility_log_analysis",
                    "application": "SCE_log_analyzer",
                    "version": "1.0"
                }
            }
            dataset.append(training_item)
    
    # Add additional generated examples with variations
    additional_examples = generate_additional_examples()
    dataset.extend(additional_examples)
    
    return dataset

def generate_additional_examples():
    """Generate additional training examples with variations"""
    
    additional_data = []
    
    # Error classification variations
    error_examples = [
        {
            "input": "Classify this power system log: '2024-01-16 22:15:30 ERROR FEEDER_201 Outage detected on circuit FEEDER_201 DIST_000567 SECTOR_15'",
            "output": "**Issue Classification: DISTRIBUTION OUTAGE**\n\n**Issue Type:** Circuit Outage\n**Severity:** HIGH\n**Component:** FEEDER_201\n**Location:** SECTOR_15\n**Problem:** Complete power loss on distribution feeder\n\n**Immediate Actions:**\n1. Dispatch emergency crew to affected area\n2. Check for visible damage (storms, vehicle accidents, equipment failure)\n3. Attempt remote switching to isolate fault\n4. Notify customer service of affected customers\n5. Estimate restoration time and communicate to customers\n\n**Impact:** Power outage to residential and commercial customers in SECTOR_15"
        },
        {
            "input": "What does this generation log indicate? '2024-01-16 14:45:12 WARNING SOLAR_FARM_B Generator output: 45.2 MW GEN_000123 OP_5'",
            "output": "**PERFORMANCE ANALYSIS: SOLAR_FARM_B**\n\n**Issue Type:** Reduced Solar Generation\n**Severity:** MEDIUM\n**Current Output:** 45.2 MW (below expected capacity)\n\n**Possible Causes:**\n1. Cloud cover reducing solar irradiance\n2. Panel soiling or shading issues\n3. Inverter performance problems\n4. Grid curtailment due to transmission constraints\n\n**Recommended Actions:**\n1. Check weather conditions and solar irradiance data\n2. Compare with other solar facilities in region\n3. Review inverter status and alarms\n4. Check for any grid operator curtailment orders\n5. Inspect panels for soiling or physical damage\n\n**Performance Impact:** Generation below forecasted levels, may require additional conventional generation"
        }
    ]
    
    for example in error_examples:
        item = {
            "category": "Error Classification",
            "input": example["input"],
            "output": example["output"],
            "metadata": {
                "domain": "utility_log_analysis",
                "application": "SCE_log_analyzer", 
                "version": "1.0"
            }
        }
        additional_data.append(item)
    
    return additional_data

# Generate the complete dataset
fine_tuning_dataset = generate_fine_tuning_dataset()

print(f"Generated {len(fine_tuning_dataset)} fine-tuning examples")

# Save to JSON file
with open('utility_log_analysis_training_dataset.json', 'w') as f:
    json.dump(fine_tuning_dataset, f, indent=2)

# Also create a simplified CSV version for review
csv_data = []
for item in fine_tuning_dataset:
    csv_data.append({
        'category': item['category'],
        'input': item['input'][:100] + "..." if len(item['input']) > 100 else item['input'],
        'output': item['output'][:100] + "..." if len(item['output']) > 100 else item['output']
    })

df = pd.DataFrame(csv_data)
df.to_csv('training_dataset_summary.csv', index=False)

print("\nDataset files created:")
print("- utility_log_analysis_training_dataset.json (Complete dataset)")
print("- training_dataset_summary.csv (Summary for review)")

# Display first example
print("\nSample training example:")
print("Category:", fine_tuning_dataset[0]['category'])
print("Input:", fine_tuning_dataset[0]['input'][:200] + "...")
print("Output:", fine_tuning_dataset[0]['output'][:200] + "...")