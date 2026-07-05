import unittest

from src.game_framework import GameState, Nation


class IdeologyResearchTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState()
        self.nation = Nation(name="Testland", ideology="Democratic", capital="Testville")
        self.nation.resources["breakthrough_points"] = 250
        self.state.add_nation(self.nation)

    def test_researching_and_adopting_an_ideology_changes_nation_stats(self):
        self.assertTrue(self.nation.research_ideology("Communist"))
        self.assertTrue(self.nation.is_ideology_researched("Communist"))
        self.assertTrue(self.nation.adopt_ideology("Communist"))
        self.assertEqual(self.nation.ideology, "Communist")
        self.assertGreater(self.nation.war_support, 0.70)
        self.assertLess(self.nation.stability, 0.75)

    def test_ideology_research_tree_summary_lists_available_paths(self):
        summary = self.nation.ideology_research_tree_summary()
        self.assertIn("Communist", summary)
        self.assertIn("Fascist", summary)
        self.assertIn("Democratic", summary)


if __name__ == "__main__":
    unittest.main()
