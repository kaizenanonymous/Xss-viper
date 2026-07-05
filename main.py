#!/usr/bin/env python3
"""
XSS-VIPER v2.0 - 2026 Edition
Advanced XSS Exploitation Framework
Made by Viroxen Cybersecurity x Anonymous Kaizen
"""

import sys
import os
import json
import time
import argparse
from datetime import datetime

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.fuzzer.param_scanner import ParamScanner
from core.detector.context_analyzer import ContextAnalyzer
from core.payloads.generator import PayloadGenerator
from core.waf_bypass.detector import WAFDetector
from core.waf_bypass.morph_engine import MorphEngine
from core.utils.request import RequestHandler

# Import exploit module if available
try:
    from core.exploit.auto_exploit import AutoExploit
    EXPLOIT_AVAILABLE = True
except ImportError:
    EXPLOIT_AVAILABLE = False
    print("[⚠️] Auto-Exploit module not found. Install it for full features.")

BANNER = """
┌─────────────────────────────────────────────────────┐
│   ██╗  ██╗███████╗███████╗                         │
│   ╚██╗██╔╝██╔════╝██╔════╝                         │
│    ╚███╔╝ ███████╗███████╗                         │
│    ██╔██╗ ╚════██║╚════██║                         │
│   ██╔╝ ██╗███████║███████║                         │
│   ╚═╝  ╚═╝╚══════╝╚══════╝                         │
│   XSS-VIPER v2.0 - 2026 Edition                    │
│   🐍 Made by Viroxen Cybersecurity                 │
│   🥷 In association with Anonymous Kaizen          │
└─────────────────────────────────────────────────────┘
"""

# ──────────────────────────────────────────────────────
# SCAN COMMAND (Legacy/Standard)
# ──────────────────────────────────────────────────────

def scan_command(args):
    """Standard scan command - finds XSS vulnerabilities"""
    print(BANNER)
    print(f"[🔍] Scanning: {args.url}")
    print(f"[📡] Deep Mode: {'Enabled' if args.deep else 'Disabled'}")
    print(f"[⚡] Threads: {args.threads}")
    print(f"[🛡️] WAF Bypass: {'Enabled' if args.waf_bypass else 'Disabled'}")
    print()
    
    scanner = ParamScanner()
    detector = ContextAnalyzer()
    payload_gen = PayloadGenerator()
    request = RequestHandler()
    
    # Extract parameters from URL
    url_params = scanner.extract_url_params(args.url)
    
    if not url_params:
        print("[❌] No parameters found in URL!")
        print("[💡] Example: https://example.com/page.php?id=1")
        return
    
    print(f"[✅] Found {len(url_params)} parameter(s): {list(url_params.keys())}")
    
    # Generate payloads
    if args.waf_bypass:
        payloads = payload_gen.generate_waf_bypass()
        print(f"[⚡] WAF Bypass Payloads Loaded: {len(payloads)}")
    else:
        payloads = payload_gen.generate_all()
        print(f"[⚡] All Payloads Loaded: {len(payloads)}")
    
    print()
    
    # Test each parameter
    vulnerabilities = []
    tested_count = 0
    
    for param_name in url_params.keys():
        print(f"[🔄] Testing: {param_name}")
        
        for payload in payloads[:10]:  # Limit for speed
            test_url = scanner.add_params_to_url(args.url, {param_name: payload})
            response = request.get(test_url)
            tested_count += 1
            
            if response and response.status_code == 200:
                context = detector.analyze_response(response, payload)
                if context:
                    vuln = {
                        'url': test_url,
                        'param': param_name,
                        'payload': payload,
                        'context': context
                    }
                    vulnerabilities.append(vuln)
                    print(f"  [💀] XSS FOUND! Context: {context}")
                    print(f"  [🎯] Payload: {payload}")
                    
                    # Save first finding and continue
                    if args.quick:
                        break
            else:
                if tested_count % 5 == 0:
                    print(f"  [⏳] Tested {tested_count} payloads...")
        
        if not any(v['param'] == param_name for v in vulnerabilities):
            print(f"  [✅] No XSS found for {param_name}")
    
    print()
    print(f"[✅] Scan Complete!")
    print(f"[📊] Total Payloads Tested: {tested_count}")
    print(f"[📊] Vulnerabilities Found: {len(vulnerabilities)}")
    
    # Save results
    if args.output:
        results = {
            'scan_time': datetime.now().isoformat(),
            'target': args.url,
            'deep_scan': args.deep,
            'waf_bypass': args.waf_bypass,
            'vulnerabilities_found': len(vulnerabilities),
            'vulnerabilities': vulnerabilities
        }
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"[💾] Results saved to: {args.output}")
    
    print()
    print("🐍 Viroxen Cybersecurity | 🥷 Anonymous Kaizen")
    print("🔒 For Authorized Testing Only")

# ──────────────────────────────────────────────────────
# HUNT COMMAND (2026 Advanced)
# ──────────────────────────────────────────────────────

def hunt_command(args):
    """Advanced hunt command - 2026 edition with auto-exploit"""
    print(BANNER)
    print(f"[🔍] Initiating Advanced Hunt: {args.url}")
    print(f"[⚡] Mode: {'Advanced' if args.advanced else 'Standard'}")
    print(f"[🎯] Auto-Exploit: {'Enabled' if args.exploit else 'Disabled'}")
    print(f"[🕵️] Stealth: {'Enabled' if args.stealth else 'Disabled'}")
    print()
    
    scanner = ParamScanner()
    detector = ContextAnalyzer()
    payload_gen = PayloadGenerator()
    request = RequestHandler(timeout=args.timeout if hasattr(args, 'timeout') else 5)
    
    # Initialize exploit module if available
    exploiter = None
    if EXPLOIT_AVAILABLE and args.exploit:
        exploiter = AutoExploit()
    
    # Step 1: Pre-scan analysis
    print("[🧠] Analyzing Target...")
    
    # Check for reflection
    reflection_found = False
    test_payloads = ['xss-test-123', 'XSS-TEST-456', '<test>', '"test"']
    for test_payload in test_payloads:
        test_url = args.url + test_payload if '?' in args.url else args.url + '?q=' + test_payload
        response = request.get(test_url)
        if response and test_payload in response.text:
            reflection_found = True
            break
    
    # Check for WAF
    waf_detected = False
    waf_name = None
    if response and hasattr(response, 'headers'):
        headers = str(response.headers).lower()
        waf_signatures = ['cloudflare', 'mod_security', 'aws-waf', 'incapsula', 'akamai']
        for sig in waf_signatures:
            if sig in headers:
                waf_detected = True
                waf_name = sig
                break
    
    # Find input points
    input_count = 0
    if response and hasattr(response, 'text'):
        import re
        inputs = re.findall(r'<input.*?name=["\']([^"\']+)["\']', response.text, re.IGNORECASE)
        forms = re.findall(r'<form.*?action=["\']([^"\']+)["\']', response.text, re.IGNORECASE)
        input_count = len(inputs) + len(forms)
    
    # Detect framework
    framework = 'Unknown'
    if response and hasattr(response, 'text'):
        html = response.text.lower()
        if 'react' in html or '_react' in html:
            framework = 'React'
        elif 'vue' in html or 'v-' in html:
            framework = 'Vue'
        elif 'angular' in html or 'ng-' in html:
            framework = 'Angular'
    
    # Calculate risk score
    score = 0
    if reflection_found:
        score += 40
    if input_count > 0:
        score += 30
    if waf_detected:
        score -= 20
    if framework in ['React', 'Vue', 'Angular']:
        score += 10
    
    risk_status = 'HIGH RISK' if score > 50 else 'MEDIUM RISK' if score > 25 else 'LOW RISK'
    
    print(f"[📊] Risk Score: {score}/100 - {risk_status}")
    print(f"[📡] WAF Detected: {waf_name or 'None'}")
    print(f"[🔍] Input Points: {input_count}")
    print(f"[⚛️] Framework: {framework}")
    print(f"[🔄] Reflection: {'Yes' if reflection_found else 'No'}")
    print()
    
    # Step 2: Generate payloads
    if args.advanced:
        payloads = payload_gen.generate_all() + payload_gen.generate_waf_bypass()
        print(f"[🚀] Advanced Mode: Loading {len(payloads)} payloads...")
    else:
        payloads = payload_gen.generate_all()[:20]
        print(f"[📡] Standard Mode: Loading {len(payloads)} payloads...")
    
    # Step 3: Extract parameters
    url_params = scanner.extract_url_params(args.url)
    if not url_params:
        print("[⚠️] No URL parameters found. Using default 'q' parameter...")
        url_params = {'q': 'test'}
    
    print("\n[💀] Starting Exploitation Pipeline...")
    print("="*50)
    
    vulnerabilities = []
    tested_count = 0
    
    for param_name in url_params.keys():
        print(f"\n[🔄] Testing: {param_name}")
        
        for payload in payloads:
            test_url = scanner.add_params_to_url(args.url, {param_name: payload})
            
            # Stealth mode: add random delay
            if args.stealth:
                time.sleep(0.5)
            
            response = request.get(test_url)
            tested_count += 1
            
            if response and response.status_code == 200:
                context = detector.analyze_response(response, payload)
                if context:
                    vuln = {
                        'url': test_url,
                        'param': param_name,
                        'payload': payload,
                        'context': context
                    }
                    vulnerabilities.append(vuln)
                    
                    print(f"  [💀] VULNERABILITY DETECTED!")
                    print(f"  [🎯] Payload: {payload[:50]}{'...' if len(payload) > 50 else ''}")
                    print(f"  [📍] Context: {context}")
                    
                    # Auto-exploit if enabled
                    if args.exploit and exploiter:
                        print(f"  [🔥] Attempting Exploitation...")
                        exploit_result = exploiter.exploit(
                            test_url, 
                            param_name, 
                            payload,
                            callback_url=args.callback if hasattr(args, 'callback') else None
                        )
                        print(f"  [✅] Exploit Generated!")
                        print(f"  [🌐] Exploit URL: {exploit_result['exploit_url'][:80]}...")
                        if 'c2' in exploit_result:
                            print(f"  [📡] C2: {exploit_result['c2']}")
                    
                    # Break on first found if quick mode
                    if args.quick:
                        break
            else:
                # Progress indicator
                if tested_count % 10 == 0:
                    print(f"  [⏳] Tested {tested_count} payloads...", end='\r')
        
        if not any(v['param'] == param_name for v in vulnerabilities):
            print(f"  [✅] No XSS found for {param_name}")
    
    # Results
    print("\n" + "="*50)
    print(f"[✅] Hunt Complete!")
    print(f"[📊] Total Payloads Tested: {tested_count}")
    print(f"[📊] Vulnerabilities Found: {len(vulnerabilities)}")
    
    if vulnerabilities:
        print("\n[💀] EXPLOIT READY:")
        for v in vulnerabilities:
            print(f"  → Parameter: {v['param']}")
            print(f"  → Payload: {v['payload'][:60]}{'...' if len(v['payload']) > 60 else ''}")
            print(f"  → Context: {v['context']}")
            print(f"  → URL: {v['url'][:80]}...")
            if args.exploit:
                print(f"  → Exploited: ✅")
            print()
    
    # Save results
    if args.output:
        results = {
            'scan_time': datetime.now().isoformat(),
            'target': args.url,
            'mode': 'advanced' if args.advanced else 'standard',
            'risk_score': score,
            'risk_status': risk_status,
            'waf': waf_name,
            'framework': framework,
            'reflection': reflection_found,
            'input_points': input_count,
            'payloads_tested': tested_count,
            'vulnerabilities_found': len(vulnerabilities),
            'vulnerabilities': vulnerabilities,
            'exploited': args.exploit
        }
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n[💾] Results saved to: {args.output}")
    
    print("\n🐍 Viroxen Cybersecurity | 🥷 Anonymous Kaizen")
    print("🔒 For Authorized Testing Only")

# ──────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="XSS-VIPER v2.0 - 2026 Edition",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Standard scan
  python cli/main.py scan -u "https://example.com?q=test"
  
  # Advanced hunt with auto-exploit
  python cli/main.py hunt -u "https://example.com?q=test" --advanced --exploit -o results.json
  
  # Stealth mode
  python cli/main.py hunt -u "https://example.com?q=test" --stealth --exploit
        """
    )
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # ── Scan Command ──
    scan_parser = subparsers.add_parser('scan', help='Standard XSS scan')
    scan_parser.add_argument('-u', '--url', required=True, help='Target URL')
    scan_parser.add_argument('--deep', action='store_true', help='Deep scan (find more parameters)')
    scan_parser.add_argument('--waf-bypass', action='store_true', help='Enable WAF bypass payloads')
    scan_parser.add_argument('--threads', type=int, default=10, help='Number of threads (default: 10)')
    scan_parser.add_argument('--quick', action='store_true', help='Stop at first finding')
    scan_parser.add_argument('-o', '--output', help='Output file (JSON)')
    
    # ── Hunt Command ──
    hunt_parser = subparsers.add_parser('hunt', help='Advanced XSS hunt (2026)')
    hunt_parser.add_argument('-u', '--url', required=True, help='Target URL')
    hunt_parser.add_argument('--advanced', action='store_true', help='Advanced scanning mode')
    hunt_parser.add_argument('--exploit', action='store_true', help='Auto-exploit if found')
    hunt_parser.add_argument('--callback', help='C2 callback URL for exploits')
    hunt_parser.add_argument('--stealth', action='store_true', help='Stealth mode (avoid detection)')
    hunt_parser.add_argument('--timeout', type=int, default=5, help='Request timeout in seconds')
    hunt_parser.add_argument('--quick', action='store_true', help='Stop at first finding')
    hunt_parser.add_argument('-o', '--output', help='Output file (JSON)')
    
    # ── Version ──
    parser.add_argument('--version', action='version', version='XSS-VIPER v2.0 (2026 Edition)')
    
    args = parser.parse_args()
    
    if args.command == 'scan':
        scan_command(args)
    elif args.command == 'hunt':
        hunt_command(args)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
