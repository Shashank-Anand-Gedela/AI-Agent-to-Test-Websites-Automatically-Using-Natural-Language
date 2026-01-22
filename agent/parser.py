import re

def parse_instruction(text):
    text = text.lower()
    steps = []

    # Helper function to extract URL
    def extract_url(text):
        common_sites = {
            "google": "https://www.google.com",
            "facebook": "https://www.facebook.com",
            "youtube": "https://www.youtube.com",
            "github": "https://github.com",
            "twitter": "https://twitter.com",
            "linkedin": "https://www.linkedin.com"
        }
        for name, url in common_sites.items():
            if name in text: return url

        match = re.search(r'(https?://[^\s]+)', text)
        if match: return match.group(0)
            
        match = re.search(r'open\s+([a-zA-Z0-9.-]+\.[a-z]{2,})', text)
        if match: return "https://" + match.group(1)
        return None

    # Helper to extract quoted text or guess the subject
    def extract_subject(text, keywords):
        # Try quotes
        match = re.search(r"['\"](.*?)['\"]", text)
        if match: return match.group(1)
        
        # Try extracting word after keyword
        for k in keywords:
            if k in text:
                parts = text.split(k)
                if len(parts) > 1:
                    # simplistic: take the next few words
                    return parts[1].strip().split(' in ')[0].strip()
        return "unknown"

    # Split instructions by 'and', 'then', or commas to handle multi-step commands
    segments = re.split(r'\s+(?:and|then)\s+|,', text)
    
    for segment in segments:
        segment = segment.strip()
        if not segment: continue

        # Navigation
        if any(w in segment for w in ["open", "launch", "visit", "go to", "navigate"]):
            url = extract_url(segment)
            if url:
                steps.append({"type": "navigate", "params": {"url": url}})
                continue # If it's purely a navigation command, move to next segment
            elif "open" in segment and len(segment.split()) < 4: 
                 # Fallback for "open google" where regex might miss if not specifically handled
                 steps.append({"type": "navigate", "params": {"url": "https://www.google.com"}})
                 continue

        # Interactions (Typos included)
        interaction_keywords = ["type", "enter", "fill", "search for", "seach for", "serach for", "search", "seach", "serach"]
        if any(w in segment for w in interaction_keywords):
            value = extract_subject(segment, interaction_keywords)
            target = "Search" 
            if "username" in segment: target = "Username"
            elif "password" in segment: target = "Password"
            
            steps.append({"type": "fill", "params": {"element_type": "input", "name": target, "value": value}})
            
            # Auto-press enter for search commands
            if any(k in segment for k in ["search", "seach", "serach"]):
                steps.append({"type": "key", "params": {"key": "Enter"}})
            continue

        # Clicks
        if any(w in segment for w in ["click", "press", "tap", "hit"]):
            target = extract_subject(segment, ["click", "press", "tap", "hit"])
            if target == "unknown":
                if "login" in segment: target = "Login"
                elif "submit" in segment: target = "Submit"
                elif "search" in segment or "seach" in segment: target = "Search"
            
            steps.append({"type": "click", "params": {"element_type": "button", "name": target}})
            continue

        # Assertions
        if "verify" in segment or "check" in segment:
            if "title" in segment:
                 steps.append({"type": "get_title", "params": {}})
            else:
                content = extract_subject(segment, ["verify", "check"])
                steps.append({"type": "assert_text", "params": {"text": content}})
            continue

        # Screenshot
        if "screenshot" in segment or "capture" in segment:
             steps.append({"type": "screenshot", "params": {}})

    return steps

