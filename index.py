import requests
from bs4 import BeautifulSoup
import re

def decode_secret_message(url):
    try:
        # Fetch the document content
        response = requests.get(url)
        response.raise_for_status()
        
        # Parse the HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the table containing the character data
        # Look for tables or any structured data containing coordinates and characters
        characters = []
        
        # Try to find table rows with coordinate data
        tables = soup.find_all('table')
        
        for table in tables:
            rows = table.find_all('tr')[1:]  # Skip header row
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    try:
                        x_coord = int(cells[0].get_text().strip())
                        character = cells[1].get_text().strip()
                        y_coord = int(cells[2].get_text().strip())
                        characters.append((x_coord, y_coord, character))
                    except (ValueError, IndexError):
                        continue
        
        # If no table found, try parsing text content for coordinate patterns
        if not characters:
            text_content = soup.get_text()
            # Look for patterns like "0 ■ 0" (coordinate character coordinate)
            pattern = r'(\d+)\s+([^\s\d])\s+(\d+)'
            matches = re.findall(pattern, text_content)
            
            for match in matches:
                try:
                    x_coord = int(match[0])
                    character = match[1]
                    y_coord = int(match[2])
                    characters.append((x_coord, y_coord, character))
                except ValueError:
                    continue
        
        if not characters:
            print("No character data found in the document.")
            return
        
        # Find the grid dimensions
        max_x = max(char[0] for char in characters)
        max_y = max(char[1] for char in characters)
        
        # Create the grid (initialize with spaces)
        grid = [[' ' for _ in range(max_x + 1)] for _ in range(max_y + 1)]

        for x, y, char in characters:
            grid[max_y - y][x] = char
        for row in grid:
            print(''.join(row))  

        message_chars = []
        for y in range(max_y + 1):
            for x in range(max_x + 1):
                if grid[y][x] != ' ' and grid[y][x].isalpha():
                    message_chars.append(grid[y][x])
        
        if message_chars:
            print(f"Message as text: {''.join(message_chars)}")
    
    except requests.RequestException as e:
        print(f"Error fetching the document: {e}")
    except Exception as e:
        print(f"Error processing the document: {e}")


# Run example
if __name__ == "__main__":
    test_url = "https://docs.google.com/document/d/e/2PACX-1vTMOmshQe8YvaRXi6gEPKKlsC6UpFJSMAk4mQjLm_u1gmHdVVTaeh7nBNFBRlui0sTZ-snGwZM4DBCT/pub"

    assessment_url = "https://docs.google.com/document/d/e/2PACX-1vRPzbNQcx5UriHSbZ-9vmsTow_R6RRe7eyAU60xIF9Dlz-vaHiHNO2TKgDi7jy4ZpTpNqM7EvEcfr_p/pub"
    decode_secret_message(assessment_url)