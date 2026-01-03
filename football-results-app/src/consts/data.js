export const footballClubsData = {
    'Legia Warszwa': ['0:2', '1:1'],
    'Lech Poznan': ['2:0', '0:1'],
    'Rakow': ['1:1', '1:0']
};

export const SEASONS = ['2021/22', '2022/23', '2023/24', '2024/25', '2025/26'];

export const uefaCountries = [
  "England",
  "Italy",
  "Spain",
  "Germany",
  "France",
  "Netherlands",
  "Portugal",
  "Belgium",
  "Turkey",
  "Czech Republic",
  "Greece",
  "Norway",
  "Poland",
  "Denmark",
  "Austria",
  "Switzerland",
  "Cyprus",
  "Scotland",
  "Sweden",
  "Israel",
  "Croatia",
  "Romania",
  "Hungary",
  "Serbia",
  "Azerbaijan",
  "Slovakia",
  "Slovenia",
  "Ukraine",
  "Bulgaria",
  "Russia",
  "Ireland",
  "Iceland",
  "Moldova",
  "Kazakhstan",
  "Armenia",
  "Latvia",
  "Bosnia-Herzegovina",
  "Finland",
  "Kosovo",
  "Faroe Islands",
  "Malta",
  "Liechtenstein",
  "Estonia",
  "Albania",
  "Lithuania",
  "Northern Ireland",
  "Andorra",
  "Belarus",
  "Luxembourg",
  "Montenegro",
  "North Macedonia",
  "Georgia",
  "Wales",
  "Gibraltar",
  "San Marino"
];

export const genericEuropeanClubs = [
    'Ajax', 'Benfica', 'Porto', 'Celtic', 'Rangers',
    'Olympiacos', 'Dinamo Zagreb', 'Shakhtar Donetsk', 'Molde', 'Qarabag',
    'Fenerbahce', 'Galatasaray', 'AEK Athens', 'Sparta Prague', 'Bodo/Glimt',
    'Slovan Bratislava', 'Ferencvaros', 'Ludogorets', 'Malmo FF', 'APOEL'
];

export const competitions = [    
    'Champions League', 'Europa League', 'Conference League'
];

export const competitionsMap = {
    'Champions League': 'UCL', 
    'Europa League': 'UEL', 
    'Conference League': 'UECL'
};

export const rounds = [
    'First qualyfing round',
    'Second qualyfing round',
    'Third qualyfing round',
    'Play-offs',
    'League Phase',
    'KO Play-offs',
    'Round of 16',
    'Quarter-finals',
    'Semi-finals',
    'Final'
];

export const roundsMap = {
    'First qualyfing round': 'FIRST_QUALIFYING',
    'Second qualyfing round': 'SECOND_QUALIFYING',
    'Third qualyfing round': 'THIRD_QUALIFYING',
    'Play-offs': 'PLAY_OFF',
    'League Phase': 'GROUP_STANDINGS',
    'KO Play-offs': 'KO_PLAY_OFF',
    'Round of 16': 'ROUND16',
    'Quarter-finals': 'QUARTER',
    'Semi-finals': 'SEMIFINAL',
    'Final': 'FINAL'
};

export const SIMULATION_OPTIONS = [
    { value: 'Manual Edit', label: 'Manual Edit' },
    { value: 'Transfermarkt Team Values', label: 'Simulate by Transfermarkt Team Values' },
    { value: 'Opta Power Ranking', label: 'Simulate by Opta Power Ranking' },
    { value: 'Randomly', label: 'Simulate Randomly' },
];

export const SIMULATION_OPTIONS_DB = {
    'Manual Edit': 'manual',
    'Transfermarkt Team Values': 'transfermarkt',
    'Opta Power Ranking': 'opta',
    'Randomly': 'random'
}

export default footballClubsData;