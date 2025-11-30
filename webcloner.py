import requests
from bs4 import BeautifulSoup
import base64
import os
from urllib.parse import urljoin

def clone_to_single_html(url, output_file):
    """Clone webpage to single HTML file with everything inlined"""
    
    print(f"[+] Fetching {url}...")
    
    # Download the webpage
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise error if download failed
    except Exception as e:
        print(f"[-] Error downloading page: {e}")
        return False
    
    # Parse the HTML
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Inline all CSS files
    print("[+] Inlining CSS...")
    for link in soup.find_all('link', rel='stylesheet'):
        if link.get('href'):
            css_url = urljoin(url, link['href'])
            try:
                css_response = requests.get(css_url, timeout=10)
                css_content = css_response.text
                
                # Create new style tag
                style_tag = soup.new_tag('style')
                style_tag.string = css_content
                
                # Replace link with style tag
                link.replace_with(style_tag)
                print(f"    ✓ Inlined: {link.get('href')}")
            except Exception as e:
                print(f"    ✗ Failed: {link.get('href')} - {e}")
    
    # Inline all JavaScript files
    print("[+] Inlining JavaScript...")
    for script in soup.find_all('script', src=True):
        js_url = urljoin(url, script['src'])
        try:
            js_response = requests.get(js_url, timeout=10)
            js_content = js_response.text
            
            # Create new script tag without src
            new_script = soup.new_tag('script')
            new_script.string = js_content
            
            # Replace old script with new one
            script.replace_with(new_script)
            print(f"    ✓ Inlined: {script['src']}")
        except Exception as e:
            print(f"    ✗ Failed: {script['src']} - {e}")
    
    # Convert images to base64
    print("[+] Converting images to base64...")
    for img in soup.find_all('img'):
        if img.get('src'):
            img_url = urljoin(url, img['src'])
            try:
                img_response = requests.get(img_url, timeout=10)
                img_data = img_response.content
                
                # Determine image type
                ext = img['src'].split('.')[-1].split('?')[0].lower()
                mime_types = {
                    'png': 'image/png',
                    'jpg': 'image/jpeg',
                    'jpeg': 'image/jpeg',
                    'gif': 'image/gif',
                    'svg': 'image/svg+xml',
                    'webp': 'image/webp'
                }
                mime = mime_types.get(ext, 'image/png')
                
                # Convert to base64
                b64_data = base64.b64encode(img_data).decode('utf-8')
                
                # Replace src with data URI
                img['src'] = f"data:{mime};base64,{b64_data}"
                print(f"    ✓ Converted: {img.get('alt', img['src'][:50])}")
            except Exception as e:
                print(f"    ✗ Failed: {img['src']} - {e}")
    
    # Save to file
    print(f"[+] Saving to {output_file}...")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))
        
        # Check file size
        size_kb = os.path.getsize(output_file) / 1024
        print(f"\n[✓] Success!")
        print(f"[✓] File: {output_file}")
        print(f"[✓] Size: {size_kb:.2f} KB")
        
        # Warn if too large for ESP32
        if size_kb > 500:
            print("\n[!] WARNING: File is large (>500KB)")
            print("[!] May not fit on ESP32 with limited storage")
            print("[!] Consider:")
            print("    - Using a simpler page")
            print("    - Removing some images")
            print("    - Compressing images first")
        
        return True
        
    except Exception as e:
        print(f"[-] Error saving file: {e}")
        return False


def main():
    """Main program"""
    
    # Print banner
    print("=" * 50)
    print("   ESP32 Web Cloner for Evil Portal")
    print("   For Authorized Penetration Testing Only")
    print("=" * 50)
    print()
    
    # Get user input
    url = input("Enter URL to clone: ").strip()
    
    # Validate URL
    if not url.startswith('http'):
        url = 'https://' + url
    
    # Get output filename
    output = input("Output filename (default: portal.html): ").strip()
    if not output:
        output = "portal.html"
    
    # Add .html extension if missing
    if not output.endswith('.html'):
        output += '.html'
    
    print()
    
    # Clone the page
    success = clone_to_single_html(url, output)
    
    if success:
        print("\n[✓] Cloning complete!")
        print(f"[✓] Ready to upload to ESP32 Marauder")
        print(f"\nNext steps:")
        print(f"1. Test the file: open {output} in a browser")
        print(f"2. Upload to ESP32 via SD card or web interface")
        print(f"3. Configure captive portal to serve this file")
    else:
        print("\n[-] Cloning failed. Check errors above.")


if __name__ == "__main__":
    main()