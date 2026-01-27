
import re

def FINAL_MATH_FIX(text):
    """
    Implementation of the user-provided FINAL_MATH_FIX function.
    """
    if not text: 
        return ""

    # 1. TABLE FIX: Remove complex equations from table cells
    # Matches: | content including = |
    # Replaces with: | See equation below |
    # Using the regex provided in the recipe logic
    def table_cell_repl(match):
        content = match.group(1)
        # Check if content looks like an equation (has = and math symbols)
        if '=' in content and (r'\\' in content or re.search(r'[πΘχρΨΦΔ]', content)):
            return f"| See equation below |"
        return match.group(0)

    # Apply to potential table cells
    text = re.sub(r'\|\s*([^|\n]*=[^|\n]*)\s*\|', table_cell_repl, text)

    # 2. [ ... ] → $$ ... $$ (Bracket to Block Math)
    def bracket_repl(match):
        content = match.group(1)
        # Guard for citations
        if re.match(r'^(\d+|Source|Ref|Figure|Table|Step|Eq\.|Page).*$', content.strip(), re.IGNORECASE):
            return f"[{content}]"
        return f"\n$$\n{content}\n$$\n"

    text = re.sub(r'\[\s*(.*?)\s*\]', bracket_repl, text, flags=re.DOTALL)

    # 3. ( ... ) with math → $$ ... $$ (Preserving user's specific regex)
    text = re.sub(
        r'\(\s*([^()]*[=\\^_{}|⟩⟨πΘχρ].*?)\s*\)',
        r'$$\1$$',
        text
    )

    # 4. Fix comma corruption
    text = re.sub(r'e\^\{,\s*i', r'e^{i', text)
    text = re.sub(r'i\s*,\s*\\sin', r'i \\sin', text)
    text = re.sub(r'i\s*,\s*\\cos', r'i \\cos', text)

    # 5. Extra Cleanup
    text = re.sub(r'<br\s*/?>', '\n\n', text, flags=re.IGNORECASE)
    
    return text

def normalize_output(text: str) -> str:
    return FINAL_MATH_FIX(text)
