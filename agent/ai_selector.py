def get_smart_selector(element_type, name):
    """
    Generates a robust Playwright selector string based on element type and name/context.
    Prioritizes user-facing attributes (role, label, text) over CSS selectors.
    """
    name = name.replace("'", "\\'") # Escape simple quotes
    
    if element_type == "input":
        # Strategy: Placeholder -> Combobox -> Searchbox -> Title -> Label -> Textbox
        return f"page.get_by_placeholder('{name}').or_(page.get_by_role('combobox', name='{name}')).or_(page.get_by_role('searchbox', name='{name}')).or_(page.get_by_title('{name}')).or_(page.get_by_label('{name}')).or_(page.get_by_role('textbox', name='{name}'))"
    
    elif element_type == "button":
        # Strategy: Role (Button) -> Text -> Title
        return f"page.get_by_role('button', name='{name}').or_(page.get_by_text('{name}'))"
    
    elif element_type == "link":
        return f"page.get_by_role('link', name='{name}')"
        
    elif element_type == "text":
        return f"page.get_by_text('{name}')"
        
    elif element_type == "generic":
        # Fallback to text match if we don't know the type
        return f"page.get_by_text('{name}')"
        
    return f"page.locator('{name}')" # Fallback to raw selector if it looks like one
