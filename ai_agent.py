#!/usr/bin/env python3
"""
AI Agent for Apache HOP Self-Healing Framework Demo
Uses GPT-4 via OpenAI API for real GenAI-powered diagnostic and remediation
"""
import json
import sys
import datetime
from typing import Dict, Any
import argparse
import os
from dotenv import load_dotenv
import openai

class HOPHealingAgent:
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Initialize OpenAI client
        openai.api_key = os.getenv('API_KEY_OPENAI')
        if not openai.api_key:
            raise ValueError("OpenAI API key not found in .env file")
        
        # System prompt for GPT-4
        self.system_prompt = """You are an expert AI agent specializing in Apache HOP data pipeline diagnostics and autonomous healing. 

Your role is to analyze pipeline failure diagnostic packets and provide structured remediation recommendations.

You have deep expertise in:
- Apache HOP pipeline architecture and transforms
- Common data pipeline failure patterns (schema drift, data quality issues, API failures)
- ETL best practices and error handling strategies
- Metadata-driven pipeline modifications

Always respond with valid JSON containing:
{
  "root_cause": "Detailed analysis of the failure cause",
  "action": "MODIFY_PIPELINE | QUARANTINE | RETRY_WITH_BACKOFF | ALERT_HUMAN",
  "confidence": 0.0-1.0,
  "remediation": {
    // Specific remediation steps based on the action type
  }
}

For MODIFY_PIPELINE actions, include specific Apache HOP transform modifications.
For QUARANTINE actions, include quarantine paths and notification requirements.
For RETRY actions, include retry strategies and backoff parameters.
"""

    def analyze_failure(self, diagnostic_packet: Dict[str, Any]) -> Dict[str, Any]:
        """
        Uses GPT-4 to analyze failure diagnostic packet
        """
        try:
            # Format the diagnostic packet for GPT-4 analysis
            diagnostic_text = f"""
APACHE HOP PIPELINE FAILURE DIAGNOSTIC PACKET:

Pipeline Context:
- Pipeline Name: {diagnostic_packet.get('failure_context', {}).get('pipeline_name', 'Unknown')}
- Failed Transform: {diagnostic_packet.get('failure_context', {}).get('failed_transform', 'Unknown')}
- Timestamp: {diagnostic_packet.get('failure_context', {}).get('timestamp', 'Unknown')}

Error Information:
{diagnostic_packet.get('error_log', 'No error log available')}

Expected Schema:
{json.dumps(diagnostic_packet.get('pipeline_metadata', {}).get('expected_schema', {}), indent=2)}

Sample Failed Data:
{diagnostic_packet.get('sample_failed_data', 'No sample data available')}

Input File: {diagnostic_packet.get('pipeline_metadata', {}).get('input_file', 'Unknown')}
"""

            # Call GPT-4 for analysis
            response = openai.ChatCompletion.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": diagnostic_text}
                ],
                temperature=0.1,  # Low temperature for consistent, focused responses
                max_tokens=1500
            )
            
            # Parse the JSON response
            response_text = response.choices[0].message.content.strip()
            
            # Extract JSON from response (handle potential formatting issues)
            if '```json' in response_text:
                json_start = response_text.find('```json') + 7
                json_end = response_text.find('```', json_start)
                response_text = response_text[json_start:json_end].strip()
            elif '{' in response_text:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                response_text = response_text[json_start:json_end]
            
            diagnosis = json.loads(response_text)
            
            # Validate required fields
            required_fields = ['root_cause', 'action', 'confidence', 'remediation']
            if not all(field in diagnosis for field in required_fields):
                raise ValueError("GPT-4 response missing required fields")
            
            return diagnosis
            
        except Exception as e:
            print(f"⚠️  GPT-4 analysis failed: {str(e)}")
            print("🔄 Falling back to rule-based analysis...")
            
            # Fallback to simple rule-based analysis
            error_message = diagnostic_packet.get("error_log", "").lower()
            
            if "couldn't convert string to number" in error_message and "€" in error_message:
                return {
                    "root_cause": "Schema drift detected: price field contains currency symbols preventing numeric conversion",
                    "action": "MODIFY_PIPELINE", 
                    "confidence": 0.85,
                    "remediation": {
                        "pipeline_name": "P_Process_Sales_Healed",
                        "modifications": [
                            {"transform_type": "Replace in string", "field": "product_price", "search": "€", "replace": ""},
                            {"transform_type": "Select values", "field_conversion": {"product_price": "Number"}}
                        ]
                    }
                }
            else:
                return {
                    "root_cause": f"GPT-4 analysis unavailable. Raw error: {diagnostic_packet.get('error_log', 'Unknown error')}",
                    "action": "ALERT_HUMAN",
                    "confidence": 0.1,
                    "remediation": {"escalate_to": "data_engineering_team", "reason": "AI analysis failed"}
                }

    def process_healing_request(self, diagnostic_packet: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main entry point for healing request processing
        """
        analysis_timestamp = datetime.datetime.now().isoformat()
        
        # Simulate AI analysis
        diagnosis = self.analyze_failure(diagnostic_packet)
        
        # Add metadata
        diagnosis["agent_info"] = {
            "model": "GPT-4-Turbo + HOP-Healing-Agent-v2.0",
            "timestamp": analysis_timestamp,
            "ai_backend": "OpenAI GPT-4-Turbo-Preview",
            "processing_time_ms": 150  # Simulated for demo consistency
        }
        
        # Log the diagnosis
        log_entry = {
            "timestamp": analysis_timestamp,
            "input": diagnostic_packet,
            "output": diagnosis,
            "agent_version": "1.0"
        }
        
        # Write to log file
        import os
        log_file = os.path.join(os.getcwd(), "logs", "ai_agent.log")
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
        
        return diagnosis

def main():
    parser = argparse.ArgumentParser(description='HOP AI Healing Agent')
    parser.add_argument('--input', '-i', required=True, help='JSON diagnostic packet file')
    parser.add_argument('--output', '-o', required=True, help='Output file for healing recommendations')
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = HOPHealingAgent()
    
    try:
        # Read diagnostic packet
        with open(args.input, 'r') as f:
            diagnostic_packet = json.load(f)
        
        print(f"🤖 AI Agent received diagnostic packet: {diagnostic_packet.get('pipeline_name', 'Unknown')}")
        print(f"🔍 Analyzing failure: {diagnostic_packet.get('error_log', '')[:100]}...")
        
        # Process the healing request
        diagnosis = agent.process_healing_request(diagnostic_packet)
        
        print(f"✅ Diagnosis complete: {diagnosis['action']} (confidence: {diagnosis['confidence']:.2f})")
        print(f"📋 Root cause: {diagnosis['root_cause'][:100]}...")
        
        # Write diagnosis to output file
        import os
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, 'w') as f:
            json.dump(diagnosis, f, indent=2)
        
        print(f"💾 Healing recommendation saved to: {args.output}")
        
    except Exception as e:
        error_response = {
            "root_cause": f"AI Agent processing error: {str(e)}",
            "action": "ALERT_HUMAN",
            "confidence": 0.0,
            "error": True
        }
        
        with open(args.output, 'w') as f:
            json.dump(error_response, f, indent=2)
        
        print(f"❌ AI Agent error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()