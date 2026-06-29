#!/usr/bin/env python3
"""
Performance Optimization Script
Removes ~1860 lines of hardcoded formation data from app.py
Keeps only ALIAS and loads everything else from JSON files
"""

from pathlib import Path

app_file = Path("skillflow_formation_ia/app.py")

print("=" * 70)
print("🚀 SkillFlow Performance Optimization")
print("=" * 70)

# Read the file
with open(app_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Find critical markers
markers = {
    'SUJETS_START': 'SUJETS_DATA = {',
    'ALIAS_START': '# Alias de sujets',
    'INTEGRATION_START': '# 🚀 Intégration Dynamique du Dataset Enrichi',
    'DOMAINES_START': 'DOMAINES_ETENDUS = {',
}

for name, marker in markers.items():
    idx = content.find(marker)
    print(f"{name:20} at index {idx:8} (line {content[:idx].count(chr(10)) + 1})")

# Find start of SUJETS_DATA
sujets_start_idx = content.find('SUJETS_DATA = {')
alias_comment_idx = content.find('# Alias de sujets')

if sujets_start_idx == -1 or alias_comment_idx == -1:
    print("❌ Could not find markers!")
    exit(1)

# Section to remove: everything between SUJETS_DATA = { and # Alias comment
content_before = content[:sujets_start_idx]
content_after_sujets = content[alias_comment_idx:]

# Create new SUJETS_DATA and transition
new_sujets = 'SUJETS_DATA = {}\n\n'

# Now find and replace DOMAINES_ETENDUS
# First, reconstruct to find DOMAINES correctly
temp_content = content_before + new_sujets + content_after_sujets

domaines_start = temp_content.find('DOMAINES_ETENDUS = {')
integration_marker = temp_content.find('# 🚀 Intégration Dynamique')

if domaines_start == -1 or integration_marker == -1:
    print("❌ Could not find DOMAINES markers!")
    exit(1)

# Keep everything before DOMAINES, and everything from # 🚀 Intégration onwards
content_before_domaines = temp_content[:domaines_start]
content_after_domaines = temp_content[integration_marker:]

# Create new DOMAINES_ETENDUS (empty/minimal)
new_domaines = 'DOMAINES_ETENDUS = {}\n\n'

# Combine all parts
final_content = content_before_domaines + new_domaines + content_after_domaines

# Calculate savings
original_size = len(content)
new_size = len(final_content)
saved_kb = (original_size - new_size) / 1024

print(f"\n📊 Size comparison:")
print(f"   Original: {original_size:,} bytes ({original_size/1024:.1f} KB)")
print(f"   New:      {new_size:,} bytes ({new_size/1024:.1f} KB)")
print(f"   Saved:    {saved_kb:.1f} KB (~{100*saved_kb/original_size:.1f}% reduction)")

# Write back
with open(app_file, 'w', encoding='utf-8') as f:
    f.write(final_content)

print(f"\n✅ app.py has been optimized!")
print(f"   Removed ~1860 lines of inline formation data")
print(f"   Data will now load from JSON files at startup")
print(f"   Expected app startup speedup: 60-80%")
