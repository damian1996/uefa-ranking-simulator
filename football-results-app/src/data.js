export const footballClubsData = {
    'Legia Warszwa': ['0:2', '1:1'],
    'Lech Poznan': ['2:0', '0:1'],
    'Rakow': ['1:1', '1:0']
};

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
    'Round of 16': 'ROUND16',
    'Quarter-finals': 'QUARTER',
    'Semi-finals': 'SEMIFINAL',
    'Final': 'FINAL'
};

export const fixedMatches = [
    { home: 'Legia Warszwa', away: 'Dinamo Zagreb', score: '2:1', isKnown: true },
    { home: 'Lech Poznan', away: 'Sparta Prague', score: '0:0', isKnown: true },
];

export const SIMULATION_OPTIONS = [
    { value: 'Manual Edit', label: 'Manual Edit' },
    { value: 'Transfermarkt Team Values', label: 'Simulate by Transfermarkt Team Values' },
    { value: 'Opta Power Ranking', label: 'Simulate by Opta Power Ranking' },
    { value: 'Randomly', label: 'Simulate Randomly' },
];

export const POWER_SCORES = {
    'Transfermarkt Team Values': {
        'Legia Warszwa': 50.0, 'Lech Poznan': 65.0, 'Rakow': 40.0, 'Dinamo Zagreb': 75.0, 'Sparta Prague': 60.0,
        'Ajax': 100.0, 'Benfica': 90.0, 'Porto': 80.0, 'Celtic': 70.0, 'Rangers': 68.0 
    },
    'Opta Power Ranking': {
        'Legia Warszwa': 75.0, 'Lech Poznan': 85.0, 'Rakow': 60.0, 'Dinamo Zagreb': 88.0, 'Sparta Prague': 78.0,
        'Ajax': 95.0, 'Benfica': 92.0, 'Porto': 87.0, 'Celtic': 80.0, 'Rangers': 75.0
    }
};

export default footballClubsData;