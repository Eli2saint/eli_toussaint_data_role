import pandas as pd

#### Task 1 ####

results = pd.read_csv("results.csv")

""" print(results.head()) """


results_bewteen_1990_2000 = results.loc[(results['date'] >= '1990-00-00') & (results['date'] <= '2000-00-00')]


total_goals = results_bewteen_1990_2000['home_score'].sum() + results_bewteen_1990_2000['away_score'].sum()


print(f"Task 1:\n {total_goals}") # Final query result


#### Task 2 ####


shootouts = pd.read_csv("shootouts.csv")

""" print(shootouts.head()) """


winners_table = shootouts['winner'].value_counts()

# Sort the table by country name alphabetically 
sorted_winners_table = winners_table.sort_index()


print(f"task 2:\n {sorted_winners_table.head()}") # Final query result


""" Consideration: If a country has no wins then they will not appear """


#### Task 3 ####

''' Most reasonable key would be a composite key: match_id which would be identified by the date and teams.
data will not be fully normalised eg one to many relationships (match to scorers). match id would look like date_hometeam_awayteam'''


goalscorers = pd.read_csv("goalscorers.csv")


# Create a match_id for each table 
def generate_match_ids(table):

    table['match_id'] = table['date'] + '_' + table['home_team'] + '_' + table['away_team']
    
    return table 

new_reults = generate_match_ids(results)
new_shootouts_with_duplicates = generate_match_ids(shootouts)
new_goalsorers_with_duplicates = generate_match_ids(goalscorers)

""" print(new_reults['match_id'].duplicated().sum())
print(new_shootouts_with_duplicates['match_id'].duplicated().sum())
print(new_goalsorers_with_duplicates['match_id'].duplicated().sum()) """


""" Found date, home_team and away_team where duplicated multiple times so dropping them  from 2 tables"""

new_shootouts = new_shootouts_with_duplicates.drop(columns=['date', 'home_team', 'away_team'])
new_goalsorers = new_goalsorers_with_duplicates.drop(columns=['date', 'home_team', 'away_team'])


""" print(new_reults.head()) """


joint_table_reults_goalscorers = pd.merge(left=new_reults, right=new_goalsorers, on="match_id")
match_table = pd.merge(left=joint_table_reults_goalscorers, right=new_shootouts, on="match_id", how='left')

print(f"Task 3:\n {match_table.head()}") # Final Output 

#### Task 4 ####
""" Select all from joint_table winners where home_score = 1 and away_score = 1  """

winners_after_1_1_draw = match_table.loc[(match_table['home_score'] == 1) & (match_table['away_score'] == 1) & (match_table['winner'].notna()), ['match_id', 'winner']] 

winners_after_1_1_draw = winners_after_1_1_draw.drop_duplicates()

print(f"Task 4:\n {winners_after_1_1_draw.head()}") # Final query 


#### Task 5 ####

""" Create a tournaments goal_scorere table with tournment as the index and then a value count of goalscorer  """

""" print(match_table.head(20))
print(match_table.columns.tolist())
 match_table has multiple match_id repeats as expected. Unsure why results has 2 repeats 
"""

# table with all goalscorers for each competition
goal_scorer = match_table.groupby(['tournament', 'scorer']).size().reset_index(name='goals_scored')

""" Misake on task 3 debugging. Final merge needed an outer join rather than an inner join
print(goal_scorer.sort_values('goals_scored', ascending=False).head(20))
print(match_table[match_table['scorer'] == 'Lionel Messi']['tournament'].value_counts)
print("Original goalscorers:", len(goalscorers))
print("After first merge:", len(joint_table_reults_goalscorers))
print("After second merge:", len(match_table))
"""
# table with tournament and the top goal scorer 
top_scorer_per_tournament = goal_scorer.loc[goal_scorer.groupby('tournament')['goals_scored'].idxmax()].copy()
""" print(top_scorer_per_tournament) """


""" Calculate the total goals per tournament """
tournament_goals = goal_scorer.groupby('tournament')['goals_scored'].sum().reset_index(name='total_goals')

""" print(tournament_goals) """
top_scorer_per_tournament = top_scorer_per_tournament.merge(tournament_goals, on='tournament', how='left')
top_scorer_per_tournament['percentage of tournament goals'] = (top_scorer_per_tournament['goals_scored'] /
                                                               top_scorer_per_tournament['total_goals'] * 100).round(2) 
top_scorer_per_tournament = top_scorer_per_tournament.drop(columns=['total_goals'])

print(f"Task 5:\n {top_scorer_per_tournament}")



#### Additional 1 ####
""" If any value in any entry == NULL, if home or away match score is less than 0, 
if minute < 0. No value should be less than 0. if goal scorers is greater than goals.
all values that should be a bool, should be a bool
"""
# Fill every column with 'no_issues'
match_table['data_issues'] = "no issues"

""" print(match_table.columns.to_list())"""

match_table.loc[match_table[['date', 'home_team', 'away_team', 'home_score', 'away_score', 'tournament', 'city', 'country', 'neutral', 'match_id', 'team', 'scorer', 'minute', 'own_goal', 'penalty']].isnull().any(axis=1), 'data_issues'] = 'missing data'
match_table.loc[(match_table[['home_score', 'away_score', 'minute']] < 0).any(axis=1), 'data_issues'] = 'negative value'

""" Goal scorers being greater than number of goals or number of listed scorers being less than the number 
of goals is an extreme edge case """

print(f"Aditional 1:\n{match_table}")

# Additional 2

fiels_to_fill_if_unknown = ['scorer', 'home_team', 'away_team', 'city', 'country', 'tournament', 'team']

match_table[fiels_to_fill_if_unknown] = match_table[fiels_to_fill_if_unknown].fillna('unknown')

print(match_table)
