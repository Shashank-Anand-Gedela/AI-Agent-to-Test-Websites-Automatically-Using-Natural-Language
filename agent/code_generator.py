import json
from agent.ai_selector import get_smart_selector

def generate_playwright_code(actions):
    lines = []
    lines.append("from playwright.sync_api import sync_playwright, expect")
    lines.append("import base64")
    lines.append("import time")
    lines.append("")
    lines.append("def run_test():")
    lines.append("    # Result structure: steps=[{description, status, logs}], screenshots=[b64, ...]")
    lines.append("    results = {'steps': [], 'screenshots': [], 'status': 'Running'}")
    lines.append("    ")
    lines.append("    try:")
    lines.append("        with sync_playwright() as p:")
    lines.append("            browser = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])")
    lines.append("            context = browser.new_context(viewport={'width': 1280, 'height': 800})")
    lines.append("            page = context.new_page()")
    lines.append("            ")
    
    for i, action in enumerate(actions):
        a_type = action.get("type", "unknown")
        
        # Step Metadata
        lines.append(f"            # --- Step {i+1}: {a_type} ---")
        lines.append("            current_step = {'name': '', 'status': 'Pending', 'log': ''}")
        
        # Action Logic
        if a_type == "navigate":
            url = action["params"].get("url")
            lines.append(f"            current_step['name'] = 'Navigate to {url}'")
            lines.append("            try:")
            lines.append(f"                page.goto('{url}', timeout=45000)")
            lines.append(f"                current_step['status'] = 'PASS'")
            lines.append(f"                current_step['log'] = 'Loaded {url}'")
            lines.append("            except Exception as e:")
            lines.append("                current_step['status'] = 'FAIL'")
            lines.append("                current_step['log'] = str(e)")
        
        elif a_type == "fill":
            elem = action["params"].get("name", "Input")
            val = action["params"].get("value", "")
            selector = get_smart_selector(action["params"].get("element_type", "input"), elem)
            
            lines.append(f"            current_step['name'] = 'Type \"{val}\" into {elem}'")
            lines.append("            try:")
            lines.append(f"                target = {selector}")
            lines.append("                target.scroll_into_view_if_needed()")
            lines.append(f"                target.fill('{val}')")
            lines.append("                current_step['status'] = 'PASS'")
            lines.append("                current_step['log'] = 'Input successful'")
            lines.append("            except Exception as e:")
            lines.append("                # AI Recovery: Strict Mode (Multiple Elements Found)")
            lines.append("                if 'strict mode violation' in str(e):")
            lines.append("                    try:")
            lines.append(f"                        target.first.fill('{val}')")
            lines.append("                        current_step['status'] = 'PASS (Auto-Fixed)'")
            lines.append("                        current_step['log'] = 'Ambiguous element; used first match'")
            lines.append("                    except Exception as e2:")
            lines.append("                        current_step['status'] = 'FAIL'")
            lines.append("                        current_step['log'] = f'Retry failed: {str(e2)}'")
            lines.append("                else:")
            lines.append("                    current_step['status'] = 'FAIL'")
            lines.append("                    current_step['log'] = str(e)")

        elif a_type == "click":
            elem = action["params"].get("name", "Button")
            selector = get_smart_selector(action["params"].get("element_type", "button"), elem)
            
            lines.append(f"            current_step['name'] = 'Click {elem}'")
            lines.append("            try:")
            lines.append(f"                target = {selector}")
            lines.append("                target.click(timeout=5000)")
            lines.append("                current_step['status'] = 'PASS'")
            lines.append("                current_step['log'] = 'Click successful'")
            lines.append("            except Exception as e:")
            lines.append("                # AI Recovery: Strict Mode or Timeout")
            lines.append("                if 'strict mode violation' in str(e):")
            lines.append("                    try:")
            lines.append("                        target.first.click(force=True)")
            lines.append("                        current_step['status'] = 'PASS (Auto-Fixed)'")
            lines.append("                        current_step['log'] = 'Ambiguous element; clicked first'")
            lines.append("                    except: current_step['status'] = 'FAIL'; current_step['log'] = str(e)")
            lines.append("                else:")
            lines.append("                    # Try force click as fallback")
            lines.append("                    try:")
            lines.append("                        target.click(force=True)")
            lines.append("                        current_step['status'] = 'PASS (Forced)'")
            lines.append("                        current_step['log'] = 'Force click successful'")
            lines.append("                    except: current_step['status'] = 'FAIL'; current_step['log'] = str(e)")
            
        elif a_type == "key":
            key = action["params"].get("key", "Enter")
            lines.append(f"            current_step['name'] = 'Press Key \"{key}\"'")
            lines.append("            try:")
            lines.append(f"                page.keyboard.press('{key}')")
            lines.append("                current_step['status'] = 'PASS'")
            lines.append(f"                current_step['log'] = 'Key {key} pressed'")
            lines.append("            except Exception as e:")
            lines.append("                current_step['status'] = 'FAIL'")
            lines.append("                current_step['log'] = str(e)")

        elif a_type == "get_title":
            lines.append(f"            current_step['name'] = 'Get Page Title'")
            lines.append("            try:")
            lines.append(f"                title = page.title()")
            lines.append("                current_step['status'] = 'PASS'")
            lines.append(f"                current_step['log'] = f'Title: {{title}}'")
            lines.append("            except Exception as e:")
            lines.append("                current_step['status'] = 'FAIL'")
            lines.append("                current_step['log'] = str(e)")
            
        elif a_type == "screenshot":
            lines.append(f"            current_step['name'] = 'Capture Screenshot'")
            lines.append("            current_step['status'] = 'PASS'")
            lines.append("            current_step['log'] = 'Screenshot captured'")

        elif a_type == "assert_text":
            txt = action["params"].get("text")
            lines.append(f"            current_step['name'] = 'Verify text \"{txt}\"'")
            lines.append("            try:")
            lines.append(f"                expect(page.locator('body')).to_contain_text('{txt}', timeout=5000)")
            lines.append("                current_step['status'] = 'PASS'")
            lines.append("                current_step['log'] = 'Text found'")
            lines.append("            except Exception as e:")
            lines.append("                current_step['status'] = 'FAIL'")
            lines.append("                current_step['log'] = 'Text not found'")
            
        else:
             lines.append(f"            current_step['name'] = 'Unknown Action: {a_type}'")
             lines.append("            current_step['status'] = 'SKIPPED'")
             lines.append("            current_step['log'] = 'Action type not handled'")
        
        # Common Post-Step Logic
        lines.append("            results['steps'].append(current_step)")
        lines.append("            page.wait_for_timeout(1000)")
        
        # Smart Screenshot: Only add if image changed
        lines.append("            try:")
        lines.append("                new_screen = base64.b64encode(page.screenshot()).decode('utf-8')")
        lines.append("                if not results['screenshots'] or results['screenshots'][-1] != new_screen:")
        lines.append("                    results['screenshots'].append(new_screen)")
        lines.append("            except: pass")

    lines.append("            browser.close()")
    lines.append("            results['status'] = 'Completed'")

    lines.append("    except Exception as e:")
    lines.append("        results['status'] = 'System Error'")
    lines.append("        results['steps'].append({'name': 'System Crash', 'status': 'FAIL', 'log': str(e)})")
    
    lines.append("    return results")
    return '\n'.join(lines)
