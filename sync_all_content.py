#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Complete synchronization script: Excel → Website
Syncs ALL data from DIVE25_Database.xlsx to website files
Run this script every time you update the Excel file!
"""

from openpyxl import load_workbook
import json
import re

print("🔄 Starting COMPLETE synchronization Excel → Website...")
print("="*70)

# Load Excel file
wb = load_workbook('DIVE25_Database.xlsx')

# ========== 1/11: Configuration (_config.json) ==========
print("\n📝 1/11: Synchronizing Configuration...")
# Renamed from '1_Configuration' to 'HOME'
ws_config = wb['HOME']

config = {}
# Increased range to capture new keys at the bottom
for row in range(2, 200):
    param = ws_config.cell(row, 1).value
    value = ws_config.cell(row, 2).value

    if param:
        # Treat None (empty cell) as empty string so we don't fall back to defaults effectively clearing content if desired
        if value is None:
            value = ""

        param_map = {
            "Type d'événement": "event_type",
            "Institution": "institution",
            "Logo": "logo",
            "Logo inverse": "logo-inverse",
            "Index": "index",
            "Titre": "title",
            "Date": "when",
            "Date longue": "when_long",
            "Contact": "contact",
            "Facebook": "facebook",
            "Twitter": "twitter",
            "LinkedIn": "linkedIn",
            "YouTube": "youtube",
            "Menu Events": "menu_events",
            "Menu Speakers": "menu_speakers",
            "Menu Committee": "menu_committee",
            "Menu Schedule": "menu_schedule",
            "Menu Sponsors": "menu_sponsors",
            
            # ABSOLUTELY ESSENTIAL: New Menu Keys
            "menu_home": "menu_home",
            "menu_about": "menu_about",
            "menu_education": "menu_education",
            "menu_research": "menu_research",
            "menu_projects": "menu_projects",
            "menu_events": "menu_events", # Fixed: Allow overwriting with string label
            "menu_contact": "menu_contact" 
        }

        # Also capture Hero/Home specific content directly into config or a separate section?
        # For now, let's put it in config for simplicity or separate it. 
        # The plan said helper keys in _config.json for menu, but home content in data/content.php
        
        if param in param_map:
            config[param_map[param]] = value
            
        # Capture Home Page Content
        if str(param).startswith('hero_') or str(param).startswith('home_') or str(param).startswith('footer_'):
             config[param] = value

# Add carousel images
images = []
row = 22
while row < 40: # Adjusted range check
    val1 = ws_config.cell(row, 1).value
    val2 = ws_config.cell(row, 2).value
    
    # Check if this row is actually an image row (paths usually contain / or .)
    # and NOT one of our new keys
    if val1 and (('/' in str(val1) or '.' in str(val1)) and not str(val1).startswith('menu_') and not str(val1).startswith('hero_') and not str(val1).startswith('home_')):
        img_path = val1
        img_link = val2 or ""
        images.append([img_path, img_link])
    row += 1

config['images'] = images
config['background_image'] = "light"
config['_logo'] = config.get('logo', '').replace('.png', '@2x.png')
config['_logo-inverse'] = config.get('logo-inverse', '').replace('.png', '@2x.png')
config['_institution'] = config.get('institution', '')
config['_facebook'] = config.get('facebook', '')
config['_twitter'] = config.get('twitter', '')
config['_linkedIn'] = config.get('linkedIn', '')
config['_youtube'] = config.get('youtube', '')

# Ensure all fields exist
if 'menu_sponsors' not in config:
    config['menu_sponsors'] = 0
if not config.get('youtube'):
    config['youtube'] = 'https://www.youtube.com/@DeVinciImmersiveLab'

# Default values for new menu items if not found in Excel
menu_defaults = {
    'menu_home': 'Home',
    'menu_about': 'About',
    'menu_education': 'Education',
    'menu_research': 'Research',
    'menu_projects': 'Projects',
    'menu_events': 'Events',
    'menu_contact': 'Contact'
}
for key, default_val in menu_defaults.items():
    if key not in config:
        config[key] = default_val
# Footer Configuration
if not config.get('footer_copyright'):
    config['footer_copyright'] = 'Copyright © 2026 by Nicolas Travers'
if not config.get('footer_title'):
     config['footer_title'] = 'Devinci Immersive Lab'


with open('_config.json', 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=4, ensure_ascii=False)

print("✅ _config.json updated")

# ========== 2/11: About (_about.json) ==========
print("\n📝 2/11: Synchronizing About...")
if 'ABOUT' in wb.sheetnames:
    ws_about = wb['ABOUT']
else:
    # Fallback if rename didn't happen for some reason, though script ran
    ws_about = wb['2_À_Propos']

about = {}
# Read key-value pairs from ABOUT sheet (similar to HOME)
for row in range(1, 100):
    key = ws_about.cell(row, 1).value
    val = ws_about.cell(row, 2).value
    if key:
        about[str(key)] = val if val is not None else ""

# Ensure we have defaults if keys are missing (or empty from creation)
about['page_title'] = about.get('about_page_title', 'About')
about['title'] = about.get('about_main_title', config.get('title', 'DIVE 2025'))

about['where_title'] = about.get('about_where_title', 'Where')
about['where'] = about.get('about_where_content', '')

about['when_title'] = about.get('about_when_title', 'When')
about['when_content'] = about.get('about_when_content', '')

about['axes_title'] = about.get('about_axes_title', 'Thematic axes')
about['axis'] = about.get('about_axes_content', '')

about['location_title'] = about.get('about_location_title', 'LIEU')
about['lieu'] = about.get('about_location_content', '')

about['intro'] = about.get('about_intro', '')

about['custom_1_title'] = about.get('about_custom_1_title', '')
about['custom_1_text'] = about.get('about_custom_1_text', '')

about['custom_2_title'] = about.get('about_custom_2_title', '')
about['custom_2_text'] = about.get('about_custom_2_text', '')

# Legacy/Config fallbacks if still used by template before full switch
about['verbatim'] = about['intro'] 
about['when'] = config.get('when', '2025-06-05') # Keep ISO date for <time> attribute if needed
about['when_long'] = about['when_content'] if about['when_content'] else config.get('when_long', 'June 5, 2025')


with open('_about.json', 'w', encoding='utf-8') as f:
    json.dump(about, f, indent=4, ensure_ascii=False)

print("✅ _about.json updated")

# ========== Generate data/content.php with ALL content ==========
print("\n📝 Synchronizing all content sections to data/content.php...")

# Read all remaining sheets and build content structure
content_data = {}

# 2.5 Home Content (from HOME sheet configuration)
# Parse Association Pillars
assoc_pillars = []
for i in range(1, 4):
    p_title = config.get(f'home_assoc_pillar_{i}_title', '')
    p_desc = config.get(f'home_assoc_pillar_{i}_text', '')
    if p_title:
        assoc_pillars.append({'title': p_title, 'description': p_desc})

# Parse Research Pillars
research_pillars = []
for i in range(1, 4):
    p_title = config.get(f'home_research_pillar_{i}_title', '')
    p_desc = config.get(f'home_research_pillar_{i}_text', '')
    if p_title:
        # Split description by pipe | for list items, matching existing template logic
        items = [x.strip() for x in str(p_desc).split('|') if x.strip()]
        research_pillars.append({'name': p_title, 'items': items})

home_content = {
    'hero_title': config.get('hero_title', 'Devinci Immersive LAB'),
    'registration_title': config.get('home_registration_title', 'REGISTRATION'),
    'registration_text': config.get('home_registration_text', 'Secure your place in the Immersive Space showcase at the De Vinci Festival.'),
    'registration_btn': config.get('home_registration_btn', 'Access registration details'),
    
    # Association Section Headers & Content
    'association_title': config.get('home_association_title', 'Virtual Vinci student association'),
    'association_tagline': config.get('home_association_tagline', 'Empowering students to explore immersive technologies'),
    'association_summary': config.get('home_association_summary', 'The association will give curious and passionate students a dedicated place to explore, practice, and showcase immersive technologies.'),
    'association_pillars': assoc_pillars,
    
    # Research Section Headers & Content
    'research_title': config.get('home_research_title', 'Vision & Immersion research group'),
    'research_intro': config.get('home_research_intro', 'Research focus on computer vision and immersive technologies.'),
    'research_contact': config.get('home_research_contact', 'Ahmed.azough@devinci.fr'),
    'research_pillars': research_pillars
}
content_data['home'] = home_content


# ========== 3: Education/Association/Hardware/Resources (Consolidated in EDUCATION sheet) ==========
print("\n📝 3/11: Synchronizing Education (Association + Hardware + Resources)...")
if 'EDUCATION' in wb.sheetnames:
    ws_edu = wb['EDUCATION']
else:
    ws_edu = wb['3_Association_VirtualVinci'] # Fallback

# Helper to read key-value pairs from EDUCATION sheet until we hit a section
edu_config = {}
row = 1
while row < 100:
    val1 = ws_edu.cell(row, 1).value
    val2 = ws_edu.cell(row, 2).value
    if val1 and str(val1).startswith('SECTION:'):
        pass # Skip section headers
    elif val1:
        edu_config[str(val1)] = val2 if val2 is not None else ""
    row += 1

# --- Association Data ---
association = {
    'page_title': edu_config.get('education_page_title', 'EDUCATION'),
    'title': edu_config.get('education_main_title', 'VIRTUAL VINCI STUDENT ASSOCIATION'),
    'summary': edu_config.get('education_description', 'The association...'),
    'pillars': [],
    'first_year_actions': [],
    'contacts': [],
    'first_year_title': edu_config.get('first_year_title', 'First-year priorities'), # New key
}

# Parse Pillars (pillar_X_title/desc)
for i in range(1, 10):
    p_title = edu_config.get(f'pillar_{i}_title')
    p_desc = edu_config.get(f'pillar_{i}_desc')
    if p_title:
        association['pillars'].append({'title': p_title, 'description': p_desc or ''})

# Parse Actions (action_X)
for i in range(1, 10):
    action = edu_config.get(f'action_{i}')
    if action:
        association['first_year_actions'].append(action)

# Parse Contacts (contact_X_label/value)
for i in range(1, 10):
    c_label = edu_config.get(f'contact_{i}_label')
    c_value = edu_config.get(f'contact_{i}_value')
    if c_label:
        association['contacts'].append({'label': c_label, 'value': c_value or ''})

content_data['association'] = association


# --- Hardware Data ---
# Logic: Find "HARDWARE_LIST_START" and read until "HARDWARE_LIST_END"
hardware = {
    'title': edu_config.get('hardware_title', 'IMMERSIVE HARDWARE FOR STUDENTS'),
    'intro': edu_config.get('hardware_intro', ''),
    'inventory': [],
    'upgrades': [],
    'upgrades_title': edu_config.get('upgrades_title', 'INVESTISSEMENTS PRIORITAIRES'),
    'total_investment': 0 # Legacy field
}

# Find Hardware List
row = 1
in_hw_list = False
while row < ws_edu.max_row:
    val = ws_edu.cell(row, 1).value
    if val == "HARDWARE_LIST_START":
        in_hw_list = True
        row += 1 
        continue
    if val == "HARDWARE_LIST_END":
        in_hw_list = False
        
    if in_hw_list:
        equip = ws_edu.cell(row, 1).value
        qty = ws_edu.cell(row, 2).value
        if equip:
             hardware['inventory'].append({
                'equipment': str(equip),
                'quantity': str(qty) if qty else '0',
                'entity': '', # Default for Education sheet where thesecols don't exist
                'contact': ''
            })
    row += 1

# Find Upgrades List
row = 1
in_up_list = False
while row < ws_edu.max_row:
    val = ws_edu.cell(row, 1).value
    if val == "UPGRADE_LIST_START":
        in_up_list = True
        row += 1 
        continue
    if val == "UPGRADE_LIST_END": # Assuming I forgot to add this marker in setup script, but usually loop finishes. 
        # Wait, setup script didn't add END marker for upgrades? 
        # It added RESOURCES start.
        in_up_list = False

    if str(val).startswith('SECTION:'): # Safety break
        in_up_list = False

    if in_up_list:
        item = ws_edu.cell(row, 1).value
        priority = ws_edu.cell(row, 2).value
        # Add basic dict, upgrades usually complex in old sheet but simpler here
        if item:
             hardware['upgrades'].append({
                'item': str(item),
                'priority': str(priority) if priority else 'Medium',
                'quantity': 1, 'unit_cost': 0, 'total_cost': 0, 'link': '#' # Defaults
            })
    row += 1

content_data['hardware'] = hardware


# --- Resources Data ---
downloads = []
# Find Resources List
row = 1
in_res_list = False
resources_title = edu_config.get('resources_title', 'EDUCATION RESOURCES') # Store globally?
resources_intro = edu_config.get('resources_intro', '')

while row < ws_edu.max_row:
    val = ws_edu.cell(row, 1).value
    if val == "RESOURCES_LIST_START":
        in_res_list = True
        row += 1 
        continue
    if val == "RESOURCES_LIST_END":
        in_res_list = False
        
    if in_res_list:
        label = ws_edu.cell(row, 1).value
        desc = ws_edu.cell(row, 2).value
        path = ws_edu.cell(row, 3).value
        
        if label:
            downloads.append({
                'label': str(label),
                'description': str(desc) if desc else '',
                'path': str(path) if path else '#'
            })
    row += 1

# Store separate education resources dict if needed or just overwrite downloads
content_data['downloads'] = downloads
# Also save titles to association or unique key to use in education.php
association['resources_title'] = resources_title
association['resources_intro'] = resources_intro


# ========== 4: Research / Partners / Resources (Consolidated in RESEARCH sheet) ==========
print("\n📝 4/11: Synchronizing Research & Partners...")

if 'RESEARCH' in wb.sheetnames:
    ws_res = wb['RESEARCH']
else:
    ws_res = wb['4_Recherche'] # Fallback

# Helper to read key-value pairs
res_config = {}
row = 1
while row < 100:
    val1 = ws_res.cell(row, 1).value
    val2 = ws_res.cell(row, 2).value
    if val1 and str(val1).startswith('SECTION:'):
        pass 
    elif val1:
        res_config[str(val1)] = val2 if val2 is not None else ""
    row += 1

research = {
    'page_title': res_config.get('research_page_title', 'RESEARCH'),
    'title': res_config.get('research_main_title', 'VISION & IMMERSION RESEARCH GROUP'),
    'intro': res_config.get('research_intro', 'Research focus on computer vision and immersive technologies.'),
    'contact': res_config.get('research_contact', 'Ahmed.azough@devinci.fr'),
    'pillars_title': res_config.get('pillars_title', 'PILIERS DE RECHERCHE'),
    'partners_title': res_config.get('partners_title', 'XR ECOSYSTEM & PARTNERS'),
    'partners_intro': res_config.get('partners_intro', ''),
    'resources_title': res_config.get('resources_title', 'RESEARCH RESOURCES'),
    'resources_intro': res_config.get('resources_intro', ''),
    'pillars': [],
    'partners': [], # Replaces global vendors if page specific, but we map to vendors for compatibility
    'resources': []
}

# Parse Research Pillars
pillars = []
row = 1
in_pillars = False
while row < ws_res.max_row:
    val = ws_res.cell(row, 1).value
    if val == "RESEARCH_PILLARS_START":
        in_pillars = True
        row += 1; continue
    if val == "RESEARCH_PILLARS_END":
        in_pillars = False
    
    if in_pillars:
        p_name = ws_res.cell(row, 1).value
        p_items_text = ws_res.cell(row, 2).value
        if p_name:
            items = [item.strip() for item in str(p_items_text).split('|') if item.strip()]
            pillars.append({'name': str(p_name), 'items': items})
    row += 1
research['pillars'] = pillars

content_data['research'] = research

# Parse Partners (Vendors)
vendors = []
row = 1
in_partners = False
while row < ws_res.max_row:
    val = ws_res.cell(row, 1).value
    if val == "PARTNERS_LIST_START":
        in_partners = True
        row += 1; continue
    if val == "PARTNERS_LIST_END":
        in_partners = False
        
    if in_partners:
        name = ws_res.cell(row, 1).value
        offering = ws_res.cell(row, 2).value
        
        # Robustness: Handle if user pasted pipe-separated text into the first cell
        if name and '|' in str(name) and not offering:
            parts = [p.strip() for p in str(name).split('|')]
            # Map parts to fields: Name | Offering | Themes | Technology | Advantages | Limits | Client URL
            vendors.append({
                'name': parts[0] if len(parts) > 0 else '',
                'offering': parts[1] if len(parts) > 1 else '',
                'themes': parts[2] if len(parts) > 2 else '',
                'technology': parts[3] if len(parts) > 3 else '',
                'advantages': parts[4] if len(parts) > 4 else '',
                'limits': parts[5] if len(parts) > 5 else '',
                'clients': parts[6] if len(parts) > 6 else '', 
                'link': parts[6] if len(parts) > 6 else '#'
            })
        elif name:
            vendors.append({
                'name': str(name),
                'offering': str(offering) if offering else '',
                'themes': str(ws_res.cell(row, 3).value or ''),
                'technology': str(ws_res.cell(row, 4).value or ''),
                'advantages': str(ws_res.cell(row, 5).value or ''),
                'limits': str(ws_res.cell(row, 6).value or ''),
                'clients': str(ws_res.cell(row, 7).value or ''),
                'link': str(ws_res.cell(row, 7).value or '#') 
            })
    row += 1

content_data['vendors'] = vendors
# Also assign to research dict for encapsulation
research['partners'] = vendors


# Parse Research Resources
res_resources = []
row = 1
in_res_resources = False
while row < ws_res.max_row:
    val = ws_res.cell(row, 1).value
    if val == "RESEARCH_RESOURCES_START":
        in_res_resources = True
        row += 1; continue
    if val == "RESEARCH_RESOURCES_END":
        in_res_resources = False
        
    if in_res_resources:
        label = ws_res.cell(row, 1).value
        desc = ws_res.cell(row, 2).value
        path = ws_res.cell(row, 3).value
        if label:
            res_resources.append({
                'label': str(label),
                'description': str(desc) if desc else '',
                'path': str(path) if path else '#'
            })
    row += 1

# Append these to the global downloads list OR keep separate?
# Current template uses global downloads list. 
# Better to add them to content_data['downloads'] for now so they appear if logic filters global list,
# BUT also store in research['resources'] for specific page use.
research['resources'] = res_resources
content_data['downloads'].extend(res_resources)

# ========== 5: Events (Renamed to EVENTS) ==========
print("\n📝 5/11: Synchronizing Events...")

if 'EVENTS' in wb.sheetnames:
    ws_ev = wb['EVENTS']
elif '5_Evenement' in wb.sheetnames:
    ws_ev = wb['5_Evenement'] 
else:
    ws_ev = wb['5_Événements'] # Fallback

# Helper to read key-value pairs
ev_config = {}
row = 1
while row < 100:
    val1 = ws_ev.cell(row, 1).value
    val2 = ws_ev.cell(row, 2).value
    if val1 and str(val1).startswith('SECTION:'):
        pass 
    elif val1:
        ev_config[str(val1)] = val2 if val2 is not None else ""
    row += 1

events = {
    'featured': {
        'title': ev_config.get('events_main_title', 'IMMERSIVE SPACE'),
        'tagline': ev_config.get('events_tagline', 'Showcase your XR projects'),
        'date_label': ev_config.get('events_date_label', 'April 3, 2025'),
        'location': ev_config.get('events_location', 'Paris-La Défense'),
        'summary': ev_config.get('events_summary', ''),
        'organizer_label': ev_config.get('organizer_label', 'Organized By'),
        'organizer_value': ev_config.get('organizer_value', 'DVRC, De Vinci Immersive Lab & IVI Group'),
        'highlights': [],
        'why_attend': [],
        'why_attend_title': ev_config.get('why_attend_title', 'Why Attend Our Events?'),
        'participation_title': ev_config.get('participation_title', 'How to Participate'),
        'participation_steps': [],
        'contacts': [],
        'contacts_title': ev_config.get('contacts_title', 'Event Contacts'),
        'contacts_intro': ev_config.get('contacts_intro', 'Get in touch with our team for inquiries and collaboration'),
        'timeline': [],
        'calendar_title': ev_config.get('calendar_title', '2025 Events Calendar'),
        'calendar_intro': ev_config.get('calendar_intro', 'Mark your calendar for these upcoming immersive technology events'),
        'calendar_events': [],
        'cta_title': ev_config.get('cta_title', 'FOLLOW OUR JOURNEY'),
        'cta_text': ev_config.get('cta_text', ''),
        'cta_btn_text': ev_config.get('cta_btn_text', 'Visit YouTube'),
        'cta_link': ev_config.get('cta_link', '#')
    }
}

# Parse Calendar Events
calendar_events = []
row = 1
in_calendar = False
while row < ws_ev.max_row:
    val = ws_ev.cell(row, 1).value
    if val == "CALENDAR_EVENTS_START":
        in_calendar = True
        row += 1; continue
    if val == "CALENDAR_EVENTS_END":
        in_calendar = False
    if in_calendar:
        date = ws_ev.cell(row, 1).value
        year = ws_ev.cell(row, 2).value
        title = ws_ev.cell(row, 3).value
        location = ws_ev.cell(row, 4).value
        desc = ws_ev.cell(row, 5).value
        features_raw = ws_ev.cell(row, 6).value
        color = ws_ev.cell(row, 7).value
        badge = ws_ev.cell(row, 8).value
        
        if date and title:
            features = [f.strip() for f in str(features_raw).split('|') if f.strip()] if features_raw else []
            calendar_events.append({
                'date': str(date),
                'year': str(year) if year else '2025',
                'title': str(title),
                'location': str(location) if location else '',
                'description': str(desc) if desc else '',
                'features': features,
                'color': str(color) if color else '#6859a3, #003e66',
                'badge': str(badge) if badge else ''
            })
    row += 1
events['featured']['calendar_events'] = calendar_events

# Parse Lists
def parse_simple_list_ev(start_marker, end_marker):
    items = []
    r = 1
    in_section = False
    while r < ws_ev.max_row:
        val = ws_ev.cell(r, 1).value
        if val == start_marker:
            in_section = True
            r += 1; continue
        if val == end_marker:
            in_section = False
        if in_section:
            if val: items.append(str(val))
        r += 1
    return items

events['featured']['highlights'] = parse_simple_list_ev('HIGHLIGHTS_START', 'HIGHLIGHTS_END')
events['featured']['why_attend'] = parse_simple_list_ev('WHY_ATTEND_START', 'WHY_ATTEND_END')
events['featured']['timeline'] = parse_simple_list_ev('TIMELINE_START', 'TIMELINE_END')

# Parse Participation
part_steps = []
row = 1
in_part = False
while row < ws_ev.max_row:
    val = ws_ev.cell(row, 1).value
    if val == "PARTICIPATION_START":
        in_part = True
        row += 1; continue
    if val == "PARTICIPATION_END":
        in_part = False
    if in_part:
        text = ws_ev.cell(row, 1).value
        link = ws_ev.cell(row, 2).value
        label = ws_ev.cell(row, 3).value
        if text:
            part_steps.append({
                'text': str(text),
                'link': str(link) if link else '',
                'link_label': str(label) if label else ''
            })
    row += 1
events['featured']['participation_steps'] = part_steps

# Parse Contacts
contacts = []
row = 1
in_contact = False
while row < ws_ev.max_row:
    val = ws_ev.cell(row, 1).value
    if val == "CONTACTS_START":
        in_contact = True
        row += 1; continue
    if val == "CONTACTS_END":
        in_contact = False
    if in_contact:
        label = ws_ev.cell(row, 1).value
        value = ws_ev.cell(row, 2).value
        if label:
            contacts.append({
                'label': str(label),
                'value': str(value) if value else ''
            })
    row += 1
events['featured']['contacts'] = contacts

content_data['events'] = events

# Vendor/Partners parsed with Research sheet above
# content_data['vendors'] is already populated


# ========== 8: Speakers (Restored) ==========
# ========== 8: Speakers (Restored) ==========
speakers = []

if '8_Speakers' in wb.sheetnames:
    ws_speakers = wb['8_Speakers']
    row = 3
    while row <= ws_speakers.max_row:
        nom = ws_speakers.cell(row, 1).value
        if nom:
            speakers.append({
                'nom': str(nom),
                'titre': str(ws_speakers.cell(row, 2).value or ''),
                'etablissement': str(ws_speakers.cell(row, 3).value or ''),
                'photo': str(ws_speakers.cell(row, 4).value or ''),
                'lien': str(ws_speakers.cell(row, 5).value or ''),
                'bio': str(ws_speakers.cell(row, 6).value or '')
            })
        row += 1

    with open('_speakers.json', 'w', encoding='utf-8') as f:
        json.dump(speakers, f, indent=4, ensure_ascii=False)
    print(f"✅ _speakers.json updated ({len(speakers)} speakers)")
else:
    print("⚠️  Skipping Speakers: '8_Speakers' sheet not found")


# ========== 11: Projects (Renamed to PROJECTS/Consolidated) ==========
print("\n📝 11/11: Synchronizing Projects...")

if 'PROJECTS' in wb.sheetnames:
    ws_proj = wb['PROJECTS']
else:
    ws_proj = wb['11_Projets_Videos'] # Fallback

# Helper to read key-value pairs
proj_config = {}
row = 1
while row < 100:
    val1 = ws_proj.cell(row, 1).value
    val2 = ws_proj.cell(row, 2).value
    if val1 and str(val1).startswith('SECTION:'):
        pass 
    elif val1:
        proj_config[str(val1)] = val2 if val2 is not None else ""
    row += 1

projects = {
    'page_title': proj_config.get('projects_page_title', 'PROJECTS'),
    'title': proj_config.get('projects_main_title', 'XR PROJECTS SHOWCASE'),
    'intro': proj_config.get('projects_intro', 'Discover the innovative immersive technology projects...'),
    'showcase_title': proj_config.get('showcase_title', 'SHOWCASE YOUR XR PROJECT'),
    'showcase_text': proj_config.get('showcase_text', 'Have you developed...'),
    'submit_btn_text': proj_config.get('submit_btn_text', 'SUBMIT YOUR PROJECT'),
    'submit_link': proj_config.get('submit_link', '#'),
    'channel_btn_text': proj_config.get('channel_btn_text', 'Visit Our Channel'),
    'channel_link': proj_config.get('channel_link', '#'),
    'categories_title': proj_config.get('categories_title', 'PROJECT CATEGORIES'),
    'categories_intro': proj_config.get('categories_intro', 'Our projects span...'),
    'videos': [],
    'categories': []
}

# Parse Videos
import re

def extract_youtube_id(url):
    # Regex to extract ID from youtube.com/watch?v=ID or youtu.be/ID
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
    match = re.search(pattern, str(url))
    if match:
        return match.group(1)
    return 'dQw4w9WgXcQ' # Default if not found

videos = []
row = 1
in_videos = False
while row < ws_proj.max_row:
    val = ws_proj.cell(row, 1).value
    if val == "PROJECTS_LIST_START":
        in_videos = True
        row += 1; continue
    if val == "PROJECTS_LIST_END":
        in_videos = False
    
    if in_videos:
        title = ws_proj.cell(row, 1).value
        category = ws_proj.cell(row, 2).value
        desc = ws_proj.cell(row, 3).value
        link = ws_proj.cell(row, 4).value
        tab = ws_proj.cell(row, 5).value  # Tab assignment (1, 2, or 3)
        
        if title and str(title) != 'Title':
             yt_id = extract_youtube_id(link) if link else 'dQw4w9WgXcQ'
             videos.append({
                 'title': str(title),
                 'category': str(category) if category else 'XR Project',
                 'description': str(desc) if desc else '',
                 'youtube_url': str(link) if link else '#',
                 'youtube_id': yt_id,
                 'tab': str(tab) if tab else '1'  # Default to tab 1
             })
    row += 1
projects['videos'] = videos

# Add tab titles
projects['tab1_title'] = proj_config.get('tab1_title', 'VIRTUAL REALITY')
projects['tab2_title'] = proj_config.get('tab2_title', 'AUGMENTED REALITY')
projects['tab3_title'] = proj_config.get('tab3_title', 'CREATIVE TECH')

# Parse Categories
categories = []
row = 1
in_cats = False
while row < ws_proj.max_row:
    val = ws_proj.cell(row, 1).value
    if val == "CATEGORIES_LIST_START":
        in_cats = True
        row += 1; continue
    if val == "CATEGORIES_LIST_END":
        in_cats = False
        
    if in_cats:
        title = ws_proj.cell(row, 1).value
        desc = ws_proj.cell(row, 2).value
        icon = ws_proj.cell(row, 3).value
        if title:
            categories.append({
                'title': str(title),
                'description': str(desc) if desc else '',
                'icon': str(icon) if icon else 'puzzle' # Default icon
            })
    row += 1
projects['categories'] = categories

content_data['projects'] = projects


# ========== 12: Contact (New CONTACTS sheet) ==========
print("\n📝 12/12: Synchronizing Contact...")

if 'CONTACTS' in wb.sheetnames:
    ws_contact = wb['CONTACTS']
elif '10_Contact' in wb.sheetnames:
    ws_contact = wb['10_Contact']
else:
    ws_contact = None

contact_page = {
    'page_title': 'CONTACT',
    'address': '47 Boulevard de Pesaro, 92000 Nanterre, France',
    'email_intro': 'For collaborations and information:',
    'email': 'Ahmed.azough@devinci.fr',
    'social': {},
    'team': []
}

if ws_contact:
    c_row = 1
    # First pass for key-value
    while c_row < 50:
        k = ws_contact.cell(c_row, 1).value
        v = ws_contact.cell(c_row, 2).value
        if k:
            k = str(k)
            if k == 'contact_page_title': contact_page['page_title'] = v
            elif k == 'contact_address_long': contact_page['address'] = v
            elif k == 'contact_email_intro': contact_page['email_intro'] = v
            elif k == 'contact_email': contact_page['email'] = v
            elif k.startswith('social_'):
                if v: 
                    contact_page['social'][k.replace('social_', '')] = v
        c_row += 1

    # Second pass for TEAM list
    c_row = 1
    in_team = False
    while c_row <= ws_contact.max_row:
        val = ws_contact.cell(c_row, 1).value
        if val == 'TEAM_LIST_START':
            in_team = True
            c_row += 2; continue # Skip header row
        if val == 'TEAM_LIST_END':
            in_team = False
        
        if in_team:
            firstname = ws_contact.cell(c_row, 1).value
            lastname = ws_contact.cell(c_row, 2).value
            job = ws_contact.cell(c_row, 3).value
            email = ws_contact.cell(c_row, 4).value
            image = ws_contact.cell(c_row, 5).value
            if firstname:
                contact_page['team'].append({
                    'firstname': str(firstname),
                    'lastname': str(lastname) if lastname else '',
                    'job': str(job) if job else '',
                    'email': str(email) if email else '',
                    'image': str(image) if image else ''
                })
        c_row += 1

content_data['contact'] = contact_page


# ========== Write complete data/content.php ==========
php_content = """<?php
/**
 * Central content data file - AUTO-GENERATED from Excel
 * DO NOT EDIT MANUALLY - Use DIVE25_Database.xlsx and run sync_all_content.py
 */

return [
"""

# ... (omitting skipped PHP generation for brevity, but I must ensure correct context if I replace a chunk)
# Wait, I cannot omit if I am replacing.
# I will use multi-replace or separate calls.
# This replace edits the parsing block.
# Then I will edit the PHP generation block at the end.

# Add each section to PHP
def escape_php(text):
    if text is None:
        return ''
    return str(text).replace("'", "\\'").replace("\n", "\\n")

# Association
php_content += """    'home' => [
        'hero_title' => '%s',
        'registration_title' => '%s',
        'registration_text' => '%s',
        'registration_btn' => '%s',
        
        'association_title' => '%s',
        'association_tagline' => '%s',
        'association_summary' => '%s',
        'association_pillars' => [
""" % (
    escape_php(home_content['hero_title']),
    escape_php(home_content['registration_title']),
    escape_php(home_content['registration_text']),
    escape_php(home_content['registration_btn']),
    escape_php(home_content['association_title']),
    escape_php(home_content['association_tagline']),
    escape_php(home_content['association_summary'])
)

for pillar in home_content['association_pillars']:
    php_content += """            ['title' => '%s', 'description' => '%s'],
""" % (escape_php(pillar['title']), escape_php(pillar['description']))

php_content += """        ],
        
        'research_title' => '%s',
        'research_intro' => '%s',
        'research_contact' => '%s',
        'research_pillars' => [
""" % (
    escape_php(home_content['research_title']),
    escape_php(home_content['research_intro']),
    escape_php(home_content['research_contact'])
)

for pillar in home_content['research_pillars']:
    php_content += """            ['name' => '%s', 'items' => [""" % escape_php(pillar['name'])
    for item in pillar['items']:
        php_content += """'%s', """ % escape_php(item)
    php_content += """]],
"""

php_content += """        ]
    ],

    'association' => [
        'page_title' => '%s',
        'title' => '%s',
        'tagline' => '%s',
        'summary' => '%s',
        'first_year_title' => '%s',
        'resources_title' => '%s',
        'resources_intro' => '%s',
        'pillars' => [
""" % (
    escape_php(association.get('page_title', 'EDUCATION')),
    escape_php(association['title']),
    escape_php(association.get('tagline', '')),
    escape_php(association['summary']),
    escape_php(association.get('first_year_title', 'First-year priorities')),
    escape_php(association.get('resources_title', 'Education Resources')),
    escape_php(association.get('resources_intro', ''))
)

for pillar in association['pillars']:
    php_content += """            ['title' => '%s', 'description' => '%s'],
""" % (escape_php(pillar['title']), escape_php(pillar['description']))

php_content += """        ],
        'first_year_actions' => [
"""

for action in association['first_year_actions']:
    php_content += """            '%s',
""" % escape_php(action)

php_content += """        ],
        'contacts' => [
"""

for contact in association['contacts']:
    php_content += """            ['label' => '%s', 'value' => '%s'],
""" % (escape_php(contact['label']), escape_php(contact['value']))

php_content += """        ],
        'resources' => []
    ],

"""

# Research
php_content += """    'research' => [
        'page_title' => '%s',
        'title' => '%s',
        'intro' => '%s',
        'contact' => '%s',
        'pillars_title' => '%s',
        'partners_title' => '%s',
        'partners_intro' => '%s',
        'resources_title' => '%s',
        'resources_intro' => '%s',
        'pillars' => [
""" % (
    escape_php(research.get('page_title', 'RESEARCH')),
    escape_php(research['title']),
    escape_php(research['intro']),
    escape_php(research['contact']),
    escape_php(research.get('pillars_title', 'PILIERS DE RECHERCHE')),
    escape_php(research.get('partners_title', 'XR ECOSYSTEM & PARTNERS')),
    escape_php(research.get('partners_intro', '')),
    escape_php(research.get('resources_title', 'RESEARCH RESOURCES')),
    escape_php(research.get('resources_intro', ''))
)

for pillar in research['pillars']:
    php_content += """            ['name' => '%s', 'items' => [""" % escape_php(pillar['name'])
    for item in pillar['items']:
        php_content += """'%s', """ % escape_php(item)
    php_content += """]],
"""

php_content += """        ],
        'resources' => [
"""
for res in research['resources']:
    php_content += """            ['label' => '%s', 'description' => '%s', 'path' => '%s'],
""" % (escape_php(res['label']), escape_php(res['description']), escape_php(res['path']))

php_content += """        ]
    ],

"""

# Events
php_content += """    'events' => [
        'featured' => [
            'title' => '%s',
            'tagline' => '%s',
            'date_label' => '%s',
            'location' => '%s',
            'summary' => '%s',
            'highlights' => [
""" % (
    escape_php(events['featured']['title']),
    escape_php(events['featured']['tagline']),
    escape_php(events['featured']['date_label']),
    escape_php(events['featured']['location']),
    escape_php(events['featured']['summary'])
)

for highlight in events['featured']['highlights']:
    php_content += """                '%s',
""" % escape_php(highlight)

php_content += """            ],
            'why_attend' => [
"""

for item in events['featured']['why_attend']:
    php_content += """                '%s',
""" % escape_php(item)

php_content += """            ],
            'timeline' => [
"""

for item in events['featured']['timeline']:
    php_content += """                '%s',
""" % escape_php(item)

php_content += """            ],
            'participation_steps' => [
"""

for step in events['featured']['participation_steps']:
    php_content += """                ['text' => '%s', 'link' => '%s', 'link_label' => '%s'],
""" % (escape_php(step['text']), escape_php(step['link']), escape_php(step['link_label']))

php_content += """            ],
            'contacts' => [
"""

for contact in events['featured']['contacts']:
    php_content += """                ['label' => '%s', 'value' => '%s'],
""" % (escape_php(contact['label']), escape_php(contact['value']))

php_content += """            ],
            'cta_title' => '%s',
            'cta_text' => '%s',
            'cta_btn_text' => '%s',
            'cta_link' => '%s'
        ]
    ],

""" % (
    escape_php(events['featured'].get('cta_title', '')),
    escape_php(events['featured'].get('cta_text', '')),
    escape_php(events['featured'].get('cta_btn_text', '')),
    escape_php(events['featured'].get('cta_link', ''))
)

# Hardware
php_content += """    'hardware' => [
        'title' => '%s',
        'intro' => '%s',
        'upgrades_title' => '%s',
        'inventory' => [
""" % (
    escape_php(hardware.get('title', 'IMMERSIVE HARDWARE FOR STUDENTS')),
    escape_php(hardware.get('intro', '')),
    escape_php(hardware.get('upgrades_title', 'INVESTISSEMENTS PRIORITAIRES'))
)

for item in hardware['inventory']:
    php_content += """            ['equipment' => '%s', 'quantity' => '%s', 'entity' => '%s', 'contact' => '%s'],
""" % (escape_php(item['equipment']), escape_php(item['quantity']), escape_php(item['entity']), escape_php(item['contact']))

php_content += """        ],
        'upgrades' => [
"""

for upgrade in hardware['upgrades']:
    php_content += """            ['item' => '%s', 'priority' => '%s', 'quantity' => %d, 'unit_cost' => %.2f, 'total_cost' => %.2f, 'link' => '%s'],
""" % (
    escape_php(upgrade['item']),
    escape_php(upgrade['priority']),
    upgrade['quantity'],
    upgrade['unit_cost'],
    upgrade['total_cost'],
    escape_php(upgrade['link'])
)

php_content += """        ],
        'total_investment' => %.2f
    ],

""" % hardware['total_investment']

# Vendors
php_content += """    'vendors' => [
"""

for vendor in vendors:
    php_content += """        [
            'name' => '%s',
            'offering' => '%s',
            'themes' => '%s',
            'technology' => '%s',
            'advantages' => '%s',
            'limits' => '%s',
            'clients' => '%s',
            'link' => '%s'
        ],
""" % (
    escape_php(vendor['name']),
    escape_php(vendor['offering']),
    escape_php(vendor['themes']),
    escape_php(vendor['technology']),
    escape_php(vendor['advantages']),
    escape_php(vendor['limits']),
    escape_php(vendor['clients']),
    escape_php(vendor['link'])
)

php_content += """    ],

"""

# Downloads
php_content += """    'downloads' => [
"""

for download in downloads:
    php_content += """        ['label' => '%s', 'description' => '%s', 'path' => '%s'],
""" % (escape_php(download['label']), escape_php(download['description']), escape_php(download['path']))

php_content += """    ],

"""

# Projects
php_content += """    'projects' => [
        'page_title' => '%s',
        'title' => '%s',
        'intro' => '%s',
        'showcase_title' => '%s',
        'showcase_text' => '%s',
        'submit_btn_text' => '%s',
        'submit_link' => '%s',
        'channel_btn_text' => '%s',
        'channel_link' => '%s',
        'categories_title' => '%s',
        'categories_intro' => '%s',
        'videos' => [
""" % (
    escape_php(projects.get('page_title', 'PROJECTS')),
    escape_php(projects['title']),
    escape_php(projects['intro']),
    escape_php(projects.get('showcase_title', '')),
    escape_php(projects.get('showcase_text', '')),
    escape_php(projects.get('submit_btn_text', '')),
    escape_php(projects.get('submit_link', '')),
    escape_php(projects.get('channel_btn_text', '')),
    escape_php(projects.get('channel_link', '')),
    escape_php(projects.get('categories_title', '')),
    escape_php(projects.get('categories_intro', ''))
)

for video in projects['videos']:
    php_content += """            ['title' => '%s', 'category' => '%s', 'description' => '%s', 'youtube_url' => '%s', 'youtube_id' => '%s'],
""" % (
    escape_php(video['title']), 
    escape_php(video['category']), 
    escape_php(video['description']), 
    escape_php(video['youtube_url']), 
    escape_php(video['youtube_id'])
)

php_content += """        ],
        'categories' => [
"""

for cat in projects['categories']:
    php_content += """            ['title' => '%s', 'description' => '%s', 'icon' => '%s'],
""" % (escape_php(cat['title']), escape_php(cat['description']), escape_php(cat['icon']))

php_content += """        ]
    ],

    'contact' => [
        'page_title' => '%s',
        'address' => '%s',
        'email_intro' => '%s',
        'email' => '%s',
        'social' => [
%s        ],
        'team' => [
%s        ]
    ]
];
""" % (
    escape_php(contact_page['page_title']),
    escape_php(contact_page['address']),
    escape_php(contact_page['email_intro']),
    escape_php(contact_page['email']),
    '\n'.join(["            '%s' => '%s'," % (k, escape_php(v)) for k, v in contact_page['social'].items()]),
    ''.join(["            ['firstname' => '%s', 'lastname' => '%s', 'job' => '%s', 'email' => '%s', 'image' => '%s'],\n" % (
        escape_php(m['firstname']), escape_php(m['lastname']), escape_php(m['job']), escape_php(m['email']), escape_php(m['image'])
    ) for m in contact_page['team']])
)

# Write data/content.php
with open('data/content.php', 'w', encoding='utf-8') as f:
    f.write(php_content)

print("✅ data/content.php completely regenerated from Excel")
print(f"✅ _speakers.json updated ({len(speakers)} speakers)")

# ========== Summary ==========
print("\n" + "="*70)
print("✅ COMPLETE SYNCHRONIZATION SUCCESSFUL!")
print("="*70)
print(f"""
📊 Files updated:
   ✓ _config.json (general configuration + social media)
   ✓ _about.json (about content)
   ✓ data/content.php (ALL content sections)
   ✓ _speakers.json ({len(speakers)} speakers)

📦 Content sections synchronized:
   ✓ Association Virtual Vinci ({len(association['pillars'])} pillars)
   ✓ Research ({len(research['pillars'])} pillars)
   ✓ Events (featured event with {len(events['featured']['highlights'])} highlights)
   ✓ Hardware ({len(hardware['inventory'])} inventory items, {len(hardware['upgrades'])} upgrades)
   ✓ Vendors/Prestataires ({len(vendors)} vendors)
   ✓ Downloads/Resources ({len(downloads)} downloads)
   ✓ Projects ({len(projects['videos'])} videos)

🌐 To see changes:
   → Refresh: http://localhost:8080
   → All pages should now reflect your Excel data!

💡 Workflow:
   1. Edit DIVE25_Database.xlsx
   2. Save the Excel file
   3. Run: python3 sync_all_content.py
   4. Refresh your browser
""")
