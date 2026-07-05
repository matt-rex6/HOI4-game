import unittest

from src.game_framework import GameState, Nation, MapTile, Region, UnitTemplate, UnitType, Division, Army


class SpecialUnitResearchTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState()
        self.nation = Nation(name="Testland", ideology="Democratic", capital="Testville")
        self.nation.resources["breakthrough_points"] = 200
        self.state.add_nation(self.nation)

        self.state.add_province(type("Province", (), {"id": 1, "name": "Testville", "region": Region.EUROPE, "owner": "Testland", "infrastructure": 1, "fortification": 0, "tile_ids": [], "resources": {}})())

        self.state.add_tile(MapTile(id=1, name="Coastal Outpost", province_id=1, region=Region.EUROPE, owner="Testland", terrain_type="Coastal", movement_cost=2))
        self.state.add_tile(MapTile(id=2, name="Mountain Ridge", province_id=1, region=Region.EUROPE, owner="Testland", terrain_type="Mountain", movement_cost=2, high_ground=True))

        template = UnitTemplate(
            name="Marine Template",
            unit_type=UnitType.MARINES,
            base_attack=10,
            base_defense=8,
            base_breakthrough=4,
            base_organization=8,
            speed=16,
            supply_use=1.0,
            manpower_cost=1000,
            money_cost=100,
        )
        self.state.add_unit_template(template)

        division = Division(id=1, name="Marine Division", nation="Testland", template_name="Marine Template", location=1, strength=1.0, organization=1.0)
        self.state.add_division(division)
        self.state.add_army(Army(id=1, name="Test Army", nation="Testland", location=1, division_ids=[1]))

    def test_research_unlocks_special_units_and_environment_bonuses(self):
        self.assertTrue(self.nation.research_special_unit("Marines"))
        self.assertTrue(self.nation.is_special_unit_researched("Marines"))
        bonus = self.state.calculate_special_unit_environment_bonus(1, 1)
        self.assertGreaterEqual(bonus["communication"], 0.05)
        self.assertGreaterEqual(bonus["movement"], 0.10)


if __name__ == "__main__":
    unittest.main()
