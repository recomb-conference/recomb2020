import os
import glob
import re
from bs4 import BeautifulSoup

# Paths
TARGET_DIR = "/home/calkan/angarya/editorial/recomb/websites/wix/recomb2020"
BASE_URL = "https://sistemacongressi.wixsite.com/recomb2020"

CUSTOM_STYLE = """
/* Custom overrides for RECOMB 2020 offline static mirror */

/* 1. Force visibility of elements hidden by Wix's prewarmup */
.hidden-during-prewarmup,
[data-hide-prejs="true"] {
  visibility: visible !important;
  opacity: 1 !important;
}

/* Remove top gap caused by Wix ads spacer variables */
:root {
  --wix-ads-height: 0px !important;
  --wix-ads-top-height: 0px !important;
  --wix-ads-top-height-without-banner: 0px !important;
}

#WIX_ADS,
#WIX_ADS-placeholder {
  display: none !important;
  height: 0px !important;
}

#SITE_HEADER {
  top: 0px !important;
}

/* 2. Fix Pinned Layers Layout and Pointer Events */
/* Position the menu container to the right and auto-size it to avoid overlapping the logos */
#comp-j6gqwjnf-pinned-layer {
  position: fixed !important;
  top: 0 !important;
  left: 0 !important;
  width: 100% !important;
  height: 50px !important;
  z-index: 99999 !important;
  pointer-events: none !important;
  display: block !important;
}

#comp-j6gqwjnf {
  position: absolute !important;
  right: 20px !important;
  top: 0 !important;
  width: auto !important;
  height: 50px !important;
  pointer-events: auto !important;
  display: block !important;
}

#comp-j6gqwjnfnavContainer {
  position: relative !important;
  width: auto !important;
  height: 100% !important;
  display: block !important;
  pointer-events: auto !important;
}

#comp-j6gqwjnfitemsContainer {
  position: relative !important;
  display: flex !important;
  flex-direction: row !important;
  justify-content: flex-end !important;
  align-items: center !important;
  width: auto !important;
  height: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
  list-style: none !important;
  box-sizing: border-box !important;
  pointer-events: auto !important;
}

/* Allow pointer events and flex layout on menu list items */
#comp-j6gqwjnfitemsContainer > li {
  pointer-events: auto !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  height: 100% !important;
  margin: 0 !important;
  padding: 0 10px !important; /* Spacing between menu items */
  box-sizing: border-box !important;
  position: relative !important;
}

/* Style the links and button trigger inside li */
#comp-j6gqwjnfitemsContainer > li > a,
#comp-j6gqwjnfitemsContainer > li > div[role="button"] {
  display: flex !important;
  align-items: center !important;
  height: 100% !important;
  text-decoration: none !important;
  cursor: pointer !important;
}

/* Ensure all header containers allow overflow so dropdowns are not clipped */
.comp-j6gqwjnf-pinned-layer,
.pinnedTopRight,
.H5oXMS,
.MV6Z4B,
#SITE_HEADER,
.wixui-header,
#comp-j6gqwjnf,
#comp-j6gqwjnfnavContainer,
#comp-j6gqwjnfitemsContainer,
#comp-j6gqwjnfitemsContainer > li {
  overflow: visible !important;
}

/* Ensure logo layers do not block pointer events for elements below */
#comp-jxufzuwg-pinned-layer,
#comp-jypl99dr-pinned-layer {
  position: fixed !important;
  z-index: 99999 !important;
  pointer-events: none !important;
}

#comp-jxufzuwg,
#comp-jypl99dr {
  pointer-events: auto !important;
}

/* 3. Dropdown Menu Hover behavior (pure CSS) */
.wixui-dropdown-menu__item {
  position: relative !important;
}

.wixui-dropdown-menu__item > ul {
  display: none !important;
}

.wixui-dropdown-menu__item:hover > ul {
  display: block !important;
  visibility: visible !important;
  opacity: 1 !important;
  position: absolute !important;
  top: 100% !important;
  left: 0 !important;
  right: auto !important;
  background-color: #ffffff !important;
  box-shadow: 0px 8px 16px 0px rgba(0,0,0,0.15) !important;
  padding: 10px 0 !important;
  z-index: 99999 !important;
  list-style: none !important;
  min-width: 180px !important;
  margin: 0 !important;
  border: 1px solid #e0e0e0 !important;
  border-radius: 4px !important;
  text-align: left !important;
  pointer-events: auto !important;
}

/* Bridge hover gap to prevent premature dropdown close */
.wixui-dropdown-menu__item:hover > ul::before {
  content: "" !important;
  position: absolute !important;
  top: -35px !important;
  left: 0 !important;
  width: 100% !important;
  height: 35px !important;
  background: transparent !important;
}

.wixui-dropdown-menu__item > ul li {
  display: block !important;
  padding: 0 !important;
  margin: 0 !important;
  pointer-events: auto !important;
}

.wixui-dropdown-menu__item > ul li a {
  display: block !important;
  padding: 8px 20px !important;
  color: #3b3b3b !important;
  text-decoration: none !important;
  font-family: sans-serif !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  transition: background-color 0.2s ease, color 0.2s ease !important;
  pointer-events: auto !important;
}

.wixui-dropdown-menu__item > ul li a:hover {
  background-color: #f5f5f5 !important;
  color: #841A27 !important;
  text-decoration: none !important;
}

/* 4. Disable View Transitions and page transitions to prevent navigation hangs */
::view-transition,
::view-transition-group(*),
::view-transition-old(*),
::view-transition-new(*) {
  display: none !important;
  animation: none !important;
}

:root {
  view-transition-name: none !important;
}

#SITE_PAGES,
.bWoigz,
.sAGPNe,
.yifJnQ,
.gG6uhp {
  opacity: 1 !important;
  transition: none !important;
  animation: none !important;
}
"""

def clean_url(href):
    if not href:
        return href
    
    # Check if this points to the base wix site
    if href.startswith(BASE_URL):
        rel = href[len(BASE_URL):]
        # Clean leading slash
        if rel.startswith('/'):
            rel = rel[1:]
        
        # Split anchor/query
        query_parts = rel.split('?')
        rel_no_query = query_parts[0]
        query = "?" + query_parts[1] if len(query_parts) > 1 else ""
        
        anchor_parts = rel_no_query.split('#')
        page = anchor_parts[0]
        anchor = "#" + anchor_parts[1] if len(anchor_parts) > 1 else ""
        
        if not page or page == '/':
            return "index.html" + anchor
        
        return f"{page}.html{anchor}"
        
    return href

def process_file(filepath):
    print(f"Processing: {os.path.basename(filepath)}")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    soup = BeautifulSoup(content, 'html.parser')
    
    # 1. Remove all scripts
    for script in soup.find_all('script'):
        script.decompose()
        
    # 2. Remove Wix Ads
    wix_ads = soup.find(id='WIX_ADS')
    if wix_ads:
        wix_ads.decompose()
        
    # 3. Clean all <a> links
    for a in soup.find_all('a'):
        if a.has_attr('href'):
            a['href'] = clean_url(a['href'])
            
    # 4. Inject CSS (preventing duplicates)
    head = soup.find('head')
    if head:
        for style in head.find_all('style'):
            if style.string and 'Custom overrides for RECOMB 2020' in style.string:
                style.decompose()
        
        style_tag = soup.new_tag('style')
        style_tag.string = CUSTOM_STYLE
        head.append(style_tag)
        
    # Write back
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(str(soup))

def main():
    html_files = glob.glob(os.path.join(TARGET_DIR, "*.html"))
    for filepath in html_files:
        process_file(filepath)
    print("Done processing all files.")

if __name__ == "__main__":
    main()
