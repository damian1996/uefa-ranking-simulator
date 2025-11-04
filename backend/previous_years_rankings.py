import json
import requests

def save_to_json_file(path, data):
    with open(path, 'w') as fout:
        json.dump(data, fout)

def download(current_year):
    output_path = f"data/uefa_coeffs_year_{current_year}.json"
    url = "https://comp.uefa.com/v2/coefficients"
    params = {
        "coefficientRange": "OVERALL",
        "coefficientType": "MEN_ASSOCIATION",
        "language": "EN",
        "page": "1",
        "pagesize": "60",
        "seasonYear": current_year
    }

    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
        "if-none-match": '"05a85cbb4a5c52efb0599421a829044d2"',
        "origin": "https://www.uefa.com",
        "priority": "u=1, i",
        "referer": "https://www.uefa.com/",
        "sec-ch-ua": '"Not=A?Brand";v="24", "Chromium";v="140"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Linux"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-site",
        "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "x-api-key": "ceeee1a5bb209502c6c438abd8f30aef179ce669bb9288f2d1cf2fa276de03f4"
    }

    response = requests.get(url, headers=headers, params=params)

    print(response.status_code)
    response_as_json = response.json()
    save_to_json_file(output_path, response_as_json)

    return response_as_json

def parse(response_json, path):
    members = response_json.get("data").get("members")
    parsed_members = []
    for member in members:
        parsed_members.append({
            'code': member.get("member").get("countryCode"),
            'name': member.get("member").get("countryName"),
            'ratings': [season.get("totalValue") for season in member.get("seasonRankings")[::-1][:-1]]
        })
    
    save_to_json_file(output_path, parsed_members)
    return parsed_members

if __name__ == "__main__":
    current_year = 2026
    response = download(current_year)
    output_path = f"data/uefa_coeffs.json"
    parsed_members = parse(response, output_path)
    for member in parsed_members:
        print(member)