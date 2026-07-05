import math
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, List, Optional


class Region(Enum):
    NORTH_AMERICA = "North America"
    SOUTH_AMERICA = "South America"
    EUROPE = "Europe"
    AFRICA = "Africa"
    ASIA = "Asia"
    OCEANIA = "Oceania"
    MIDDLE_EAST = "Middle East"


class Faction(Enum):
    NEUTRAL = "Neutral"
    ALLIED = "Allied"
    AXIS = "Axis"
    COMMUNIST = "Communist"


RESISTANCE_FACTION = "Rebels"


class UnitType(Enum):
    INFANTRY = "Infantry"
    ARMOR = "Armor"
    MECHANIZED = "Mechanized"
    ARTILLERY = "Artillery"
    AIRBORNE = "Airborne"
    ARMOR_SUPPORT = "Armor Support"
    ENGINEERS = "Engineers"
    HQ = "Headquarters"
    MARINES = "Marines"
    MOUNTAIN_INFANTRY = "Mountain Infantry"
    JUNGLE_INFANTRY = "Jungle Infantry"


class ProductionOrderType(Enum):
    DIVISION = "Division"
    CIVILIAN_FACTORY = "Civilian Factory"
    MILITARY_FACTORY = "Military Factory"
    INFRASTRUCTURE = "Infrastructure Upgrade"
    RAILROAD = "Railroad Line"
    POWER_PLANT = "Power Plant"
    COMMUNICATION_TOWER = "Communication Tower"
    FARM = "Farm"
    ADVANCED_RESEARCH_LAB = "Advanced Research Lab"


@dataclass
class Province:
    id: int
    name: str
    region: Region
    owner: Optional[str] = None
    infrastructure: int = 1
    fortification: int = 0
    tile_ids: List[int] = field(default_factory=list)
    resources: Dict[str, int] = field(default_factory=dict)


@dataclass
class MapTile:
    id: int
    name: str
    province_id: int
    region: Region
    owner: Optional[str] = None
    infrastructure_level: int = 1
    max_infrastructure: int = 10
    civilian_factories: int = 0
    military_factories: int = 0
    resources: Dict[str, int] = field(default_factory=dict)
    garrison_division_ids: List[int] = field(default_factory=list)
    adjacent_tile_ids: List[int] = field(default_factory=list)
    terrain_type: str = "Plains"
    movement_cost: int = 1
    defense_bonus: float = 0.0
    rail_level: int = 0
    rail_max_level: int = 5
    rail_connections: List[int] = field(default_factory=list)
    power_plants: int = 0
    communication_tower_level: int = 0
    farms: int = 0
    advanced_research_labs: int = 0
    fertile_soil: bool = False
    rich_oil_fields: bool = False
    high_ground: bool = False
    is_frontline: bool = False
    last_conquered_turn: Optional[int] = None
    resistance_level: float = 0.0

    def upgrade_infrastructure(self, amount: int = 1):
        self.infrastructure_level = min(self.max_infrastructure, self.infrastructure_level + amount)

    def can_upgrade_power_plant(self) -> bool:
        return self.power_plants < 3 and self.owner is not None

    def can_upgrade_communication_tower(self) -> bool:
        return self.communication_tower_level < 3 and self.owner is not None

    def can_upgrade_farm(self) -> bool:
        return self.farms < 3 and self.owner is not None

    def upgrade_power_plant(self, amount: int = 1):
        self.power_plants = min(3, self.power_plants + amount)

    def upgrade_communication_tower(self, amount: int = 1):
        self.communication_tower_level = min(3, self.communication_tower_level + amount)

    def upgrade_farm(self, amount: int = 1):
        self.farms = min(3, self.farms + amount)

    def can_upgrade_research_lab(self) -> bool:
        return self.advanced_research_labs < 3 and self.owner is not None

    def upgrade_research_lab(self, amount: int = 1):
        self.advanced_research_labs = min(3, self.advanced_research_labs + amount)

    def breakthrough_output(self) -> int:
        base = 0
        if self.advanced_research_labs == 1:
            base = 5
        elif self.advanced_research_labs == 2:
            base = 12
        elif self.advanced_research_labs >= 3:
            base = 22
        if self.high_ground and self.advanced_research_labs > 0:
            base += 3
        return base

    def power_output(self) -> int:
        base = 0
        if self.power_plants == 1:
            base = 10
        elif self.power_plants == 2:
            base = 22
        elif self.power_plants >= 3:
            base = 36
        if self.rich_oil_fields and self.power_plants > 0:
            base += self.power_plants * 4
        return base

    def food_output(self) -> int:
        base = 0
        if self.farms == 1:
            base = 6
        elif self.farms == 2:
            base = 14
        elif self.farms >= 3:
            base = 24
        if self.fertile_soil and self.farms > 0:
            base += self.farms * 3
        return base

    def communication_bonus(self) -> float:
        base = 0.0
        if self.communication_tower_level == 1:
            base = 0.05
        elif self.communication_tower_level == 2:
            base = 0.12
        elif self.communication_tower_level >= 3:
            base = 0.20
        if self.high_ground and self.communication_tower_level > 0:
            base += 0.06
        return base

    def factory_money_bonus(self) -> int:
        return 5 * self.civilian_factories if self.rich_oil_fields else 0

    def production_traits_summary(self) -> str:
        traits = []
        if self.fertile_soil:
            traits.append("fertile soil")
        if self.rich_oil_fields:
            traits.append("rich oil fields")
        if self.high_ground:
            traits.append("high ground")
        return ", ".join(traits) if traits else "none"

    def tile_production_profile(self) -> str:
        return (
            f"Tile {self.name} production profile:\n"
            f"  Traits: {self.production_traits_summary()}\n"
            f"  Power plants: {self.power_plants} (power output {self.power_output()})\n"
            f"  Farms: {self.farms} (food output {self.food_output()})\n"
            f"  Communication towers: {self.communication_tower_level} (communication bonus {self.communication_bonus():.2f})\n"
            f"  Advanced research labs: {self.advanced_research_labs} (breakthrough output {self.breakthrough_output()})\n"
            f"  Civilian factories: {self.civilian_factories} (oil/production bonus {self.factory_money_bonus()} money)"
        )

    def add_rail_connection(self, tile_id: int):
        if tile_id not in self.rail_connections:
            self.rail_connections.append(tile_id)

    def has_rail_connection(self, tile_id: int) -> bool:
        return tile_id in self.rail_connections

    def can_upgrade_rail(self) -> bool:
        return self.rail_level < self.rail_max_level and self.owner is not None

    def rail_supply_bonus(self) -> int:
        return self.rail_level * 2

    def effective_movement_cost(self) -> int:
        road_bonus = self.infrastructure_level // 2
        return max(1, self.movement_cost - road_bonus)

    def supply_capacity(self) -> int:
        return max(1, self.infrastructure_level * 2 + self.civilian_factories)

    def is_supply_limited(self) -> bool:
        return self.infrastructure_level < 3

    def can_produce_units(self) -> bool:
        return self.military_factories > 0 and self.owner is not None

    def add_adjacent_tile(self, tile_id: int):
        if tile_id not in self.adjacent_tile_ids:
            self.adjacent_tile_ids.append(tile_id)

    def is_adjacent(self, tile_id: int) -> bool:
        return tile_id in self.adjacent_tile_ids

    def can_upgrade_infrastructure(self) -> bool:
        return self.infrastructure_level < self.max_infrastructure and self.owner is not None

    def mark_conquered(self, current_turn: int):
        self.last_conquered_turn = current_turn
        self.resistance_level = 0.25

    def reduce_resistance(self, amount: float):
        self.resistance_level = max(0.0, self.resistance_level - amount)

    def increase_resistance(self, amount: float):
        self.resistance_level = min(1.0, self.resistance_level + amount)

    def has_active_resistance(self) -> bool:
        return self.resistance_level > 0.0


@dataclass
class Nation:
    name: str
    ideology: str
    capital: str
    provinces: List[int] = field(default_factory=list)
    stability: float = 0.75
    war_support: float = 0.70
    resources: Dict[str, int] = field(default_factory=lambda: {
        "money": 1000,
        "manpower": 100,
        "steel": 50,
        "oil": 30,
        "food": 0,
        "power": 0,
        "mechanical_parts": 0,
        "rubber": 0,
        "computer_chips": 0,
        "breakthrough_points": 0,
        "civilian_factories": 10,
        "military_factories": 5,
    })
    relations: Dict[str, float] = field(default_factory=dict)
    tech_level: int = 1
    body_armor_level: int = 0
    infantry_rifle_level: int = 0
    researched_special_units: Dict[str, bool] = field(default_factory=dict)
    researched_ideologies: Dict[str, bool] = field(default_factory=dict)
    production_queue: List["ProductionOrder"] = field(default_factory=list)

    def body_armor_profile(self) -> str:
        profiles = ["None", "NIJ Level II", "NIJ Level IIIA", "NIJ Level III", "NIJ Level IV"]
        return profiles[min(self.body_armor_level, len(profiles) - 1)]

    def body_armor_upgrade_cost(self) -> int:
        costs = [25, 55, 110, 190]
        if self.body_armor_level >= len(costs):
            return 9999
        return costs[self.body_armor_level]

    def body_armor_defense_bonus(self) -> float:
        if self.body_armor_level == 1:
            return 0.05
        if self.body_armor_level == 2:
            return 0.11
        if self.body_armor_level == 3:
            return 0.18
        if self.body_armor_level >= 4:
            return 0.26
        return 0.0

    def can_upgrade_body_armor(self) -> bool:
        return self.body_armor_level < 4 and self.resources.get("breakthrough_points", 0) >= self.body_armor_upgrade_cost()

    def upgrade_body_armor(self) -> bool:
        if not self.can_upgrade_body_armor():
            return False
        cost = self.body_armor_upgrade_cost()
        self.resources["breakthrough_points"] -= cost
        self.body_armor_level = min(4, self.body_armor_level + 1)
        return True

    def infantry_rifle_profile(self) -> str:
        profiles = ["Bolt-action rifle", "Semi-auto rifle", "Battle rifle", "Assault rifle", "Advanced infantry rifle"]
        return profiles[min(self.infantry_rifle_level, len(profiles) - 1)]

    def infantry_rifle_upgrade_cost(self) -> int:
        costs = [30, 70, 140, 260]
        if self.infantry_rifle_level >= len(costs):
            return 9999
        return costs[self.infantry_rifle_level]

    def infantry_rifle_bonus(self) -> float:
        if self.infantry_rifle_level == 1:
            return 0.06
        if self.infantry_rifle_level == 2:
            return 0.12
        if self.infantry_rifle_level == 3:
            return 0.20
        if self.infantry_rifle_level >= 4:
            return 0.30
        return 0.0

    def can_upgrade_infantry_rifles(self) -> bool:
        return self.infantry_rifle_level < 4 and self.resources.get("breakthrough_points", 0) >= self.infantry_rifle_upgrade_cost()

    def upgrade_infantry_rifles(self) -> bool:
        if not self.can_upgrade_infantry_rifles():
            return False
        cost = self.infantry_rifle_upgrade_cost()
        self.resources["breakthrough_points"] -= cost
        self.infantry_rifle_level = min(4, self.infantry_rifle_level + 1)
        return True

    def research_special_unit(self, unit_name: str) -> bool:
        costs = {
            "Marines": 120,
            "Mountain Infantry": 140,
            "Jungle Infantry": 140,
        }
        if unit_name not in costs:
            return False
        if self.researched_special_units.get(unit_name, False):
            return True
        if self.resources.get("breakthrough_points", 0) < costs[unit_name]:
            return False
        self.resources["breakthrough_points"] -= costs[unit_name]
        self.researched_special_units[unit_name] = True
        return True

    def is_special_unit_researched(self, unit_name: str) -> bool:
        return self.researched_special_units.get(unit_name, False)

    def research_ideology(self, ideology_name: str) -> bool:
        costs = {
            "Communist": 120,
            "Fascist": 130,
            "Democratic": 100,
            "Neutral": 80,
        }
        if ideology_name not in costs:
            return False
        if self.researched_ideologies.get(ideology_name, False):
            return True
        if self.resources.get("breakthrough_points", 0) < costs[ideology_name]:
            return False
        self.resources["breakthrough_points"] -= costs[ideology_name]
        self.researched_ideologies[ideology_name] = True
        return True

    def is_ideology_researched(self, ideology_name: str) -> bool:
        return self.researched_ideologies.get(ideology_name, False)

    def adopt_ideology(self, ideology_name: str) -> bool:
        if not self.is_ideology_researched(ideology_name):
            return False
        if ideology_name == "Communist":
            self.stability = max(0.25, self.stability - 0.08)
            self.war_support = min(1.0, self.war_support + 0.12)
            self.resources["manpower"] = int(self.resources.get("manpower", 0) * 1.03)
        elif ideology_name == "Fascist":
            self.stability = max(0.20, self.stability - 0.05)
            self.war_support = min(1.0, self.war_support + 0.10)
            self.resources["military_factories"] = self.resources.get("military_factories", 0) + 1
        elif ideology_name == "Democratic":
            self.stability = min(1.0, self.stability + 0.07)
            self.war_support = max(0.2, self.war_support - 0.05)
            self.resources["civilian_factories"] = self.resources.get("civilian_factories", 0) + 1
        elif ideology_name == "Neutral":
            self.stability = min(1.0, self.stability + 0.03)
            self.war_support = max(0.2, self.war_support - 0.02)
        else:
            return False
        self.ideology = ideology_name
        return True

    def ideology_research_tree_summary(self) -> str:
        paths = []
        for ideology in ["Communist", "Fascist", "Democratic", "Neutral"]:
            status = "researched" if self.is_ideology_researched(ideology) else "available"
            if ideology == self.ideology:
                status = "active"
            paths.append(f"{ideology}({status})")
        return "Ideology tree: " + ", ".join(paths)

    def add_province(self, province_id: int):
        if province_id not in self.provinces:
            self.provinces.append(province_id)

    def remove_province(self, province_id: int):
        if province_id in self.provinces:
            self.provinces.remove(province_id)

    def available_military_factories(self) -> int:
        used = sum(order.assigned_factories for order in self.production_queue if order.order_type == ProductionOrderType.DIVISION and not order.is_complete())
        return max(0, self.resources.get("military_factories", 0) - used)

    def available_civilian_factories(self) -> int:
        used = sum(order.assigned_factories for order in self.production_queue if order.order_type == ProductionOrderType.CIVILIAN_FACTORY and not order.is_complete())
        return max(0, self.resources.get("civilian_factories", 0) - used)

    def queue_length(self) -> int:
        return len(self.production_queue)


@dataclass
class UnitTemplate:
    name: str
    unit_type: UnitType
    base_attack: float
    base_defense: float
    base_breakthrough: float
    base_organization: float
    speed: int
    supply_use: float
    manpower_cost: int
    money_cost: int = 0
    steel_cost: int = 0
    oil_cost: int = 0
    mechanical_parts_cost: int = 0
    rubber_cost: int = 0
    computer_chips_cost: int = 0
    support_slots: int = 0
    description: str = ""

    def estimate_combat_value(self) -> float:
        return self.base_attack + self.base_defense + self.base_breakthrough * 0.75


@dataclass
class Division:
    id: int
    name: str
    nation: str
    template_name: str
    location: int
    battalion_composition: Dict[str, int] = field(default_factory=dict)
    strength: float = 1.0
    organization: float = 1.0
    experience: float = 0.0
    supply: float = 1.0

    def combat_stats(self, templates: Dict[str, UnitTemplate]) -> Dict[str, float]:
        template = templates.get(self.template_name)
        if not template:
            return {"attack": 0, "defense": 0, "breakthrough": 0, "organization": self.organization}

        scale = self.strength * (0.5 + self.experience * 0.5)
        return {
            "attack": template.base_attack * scale,
            "defense": template.base_defense * scale,
            "breakthrough": template.base_breakthrough * scale,
            "organization": min(self.organization, template.base_organization),
            "speed": float(template.speed) * self.supply,
        }

    def customize_battalion(self, battalion_type: str, count: int):
        if count <= 0:
            self.battalion_composition.pop(battalion_type, None)
        else:
            self.battalion_composition[battalion_type] = count


@dataclass
class ProductionOrder:
    id: int
    nation: str
    order_type: ProductionOrderType
    division_name: str
    template_name: Optional[str]
    location: int
    target_location: Optional[int] = None
    battalion_composition: Dict[str, int] = field(default_factory=dict)
    assigned_factories: int = 1
    remaining_turns: int = 0
    total_turns: int = 0

    def is_complete(self) -> bool:
        return self.remaining_turns <= 0


@dataclass
class Army:
    id: int
    name: str
    nation: str
    location: int  # tile id
    division_ids: List[int] = field(default_factory=list)
    command_bonus: float = 0.0

    def total_strength(self, divisions: Dict[int, Division]) -> float:
        return sum(divisions[d_id].strength for d_id in self.division_ids if d_id in divisions)

    def total_organization(self, divisions: Dict[int, Division]) -> float:
        total_org = sum(divisions[d_id].organization for d_id in self.division_ids if d_id in divisions)
        return total_org / max(len(self.division_ids), 1)

    def combat_power(self, divisions: Dict[int, Division], templates: Dict[str, UnitTemplate], offense: bool = True, owner_nation: Optional[Nation] = None) -> float:
        power = 0.0
        for d_id in self.division_ids:
            division = divisions.get(d_id)
            if not division:
                continue
            stats = division.combat_stats(templates)
            unit_type = templates.get(division.template_name).unit_type if templates.get(division.template_name) else None
            if owner_nation and unit_type == UnitType.INFANTRY:
                bonus = owner_nation.infantry_rifle_bonus()
                if offense:
                    stats["attack"] *= 1.0 + bonus
                else:
                    stats["defense"] *= 1.0 + bonus * 0.8
            if owner_nation and unit_type in {UnitType.MARINES, UnitType.MOUNTAIN_INFANTRY, UnitType.JUNGLE_INFANTRY}:
                bonus = owner_nation.infantry_rifle_bonus() * 0.5
                if offense:
                    stats["attack"] *= 1.0 + bonus
                else:
                    stats["defense"] *= 1.0 + bonus * 0.8
            power += stats["attack"] if offense else stats["defense"]
        return power

    def add_division(self, division_id: int):
        if division_id not in self.division_ids:
            self.division_ids.append(division_id)

    def remove_division(self, division_id: int):
        if division_id in self.division_ids:
            self.division_ids.remove(division_id)


@dataclass
class Event:
    id: int
    title: str
    description: str
    impact: Dict[str, float]
    triggered: bool = False


@dataclass
class GameState:
    turn: int = 1
    nations: Dict[str, Nation] = field(default_factory=dict)
    provinces: Dict[int, Province] = field(default_factory=dict)
    armies: Dict[int, Army] = field(default_factory=dict)
    divisions: Dict[int, Division] = field(default_factory=dict)
    unit_templates: Dict[str, UnitTemplate] = field(default_factory=dict)
    tiles: Dict[int, MapTile] = field(default_factory=dict)
    events: Dict[int, Event] = field(default_factory=dict)

    def add_nation(self, nation: Nation):
        self.nations[nation.name] = nation

    def add_province(self, province: Province):
        self.provinces[province.id] = province

    def add_unit_template(self, template: UnitTemplate):
        self.unit_templates[template.name] = template

    def add_division(self, division: Division):
        self.divisions[division.id] = division

    def add_tile(self, tile: MapTile):
        self.tiles[tile.id] = tile
        province = self.provinces.get(tile.province_id)
        if province and tile.id not in province.tile_ids:
            province.tile_ids.append(tile.id)

    def get_tile(self, tile_id: int) -> Optional[MapTile]:
        return self.tiles.get(tile_id)

    def province_tiles(self, province_id: int) -> List[MapTile]:
        province = self.provinces.get(province_id)
        if not province:
            return []
        return [self.tiles[tile_id] for tile_id in province.tile_ids if tile_id in self.tiles]

    def connect_tiles(self, tile_id_a: int, tile_id_b: int):
        tile_a = self.tiles.get(tile_id_a)
        tile_b = self.tiles.get(tile_id_b)
        if not tile_a or not tile_b:
            return
        tile_a.add_adjacent_tile(tile_id_b)
        tile_b.add_adjacent_tile(tile_id_a)

    def get_adjacent_tiles(self, tile_id: int) -> List[MapTile]:
        tile = self.get_tile(tile_id)
        if not tile:
            return []
        return [self.tiles[adj_id] for adj_id in tile.adjacent_tile_ids if adj_id in self.tiles]

    def get_rail_connected_tiles(self, tile_id: int) -> List[MapTile]:
        tile = self.get_tile(tile_id)
        if not tile:
            return []
        return [self.tiles[rail_id] for rail_id in tile.rail_connections if rail_id in self.tiles]

    def are_tiles_adjacent(self, tile_id_a: int, tile_id_b: int) -> bool:
        tile_a = self.get_tile(tile_id_a)
        return bool(tile_a and tile_a.is_adjacent(tile_id_b))

    def add_army(self, army: Army):
        self.armies[army.id] = army

    def change_tile_owner(self, tile_id: int, new_owner: str):
        tile = self.get_tile(tile_id)
        if not tile:
            return
        tile.owner = new_owner
        tile.mark_conquered(self.turn)
        if new_owner in self.nations:
            nation = self.nations[new_owner]
            if tile.province_id not in nation.provinces:
                nation.add_province(tile.province_id)

    def add_rail_connection(self, tile_id_a: int, tile_id_b: int):
        tile_a = self.tiles.get(tile_id_a)
        tile_b = self.tiles.get(tile_id_b)
        if not tile_a or not tile_b:
            return
        tile_a.add_rail_connection(tile_id_b)
        tile_b.add_rail_connection(tile_id_a)

    def get_supply_neighbors(self, tile_id: int, nation_name: str) -> List[MapTile]:
        tile = self.get_tile(tile_id)
        if not tile:
            return []
        neighbors = []
        for neighbor in self.get_adjacent_tiles(tile_id):
            if neighbor.owner == nation_name:
                neighbors.append(neighbor)
        for rail_neighbor in self.get_rail_connected_tiles(tile_id):
            if rail_neighbor.owner == nation_name:
                neighbors.append(rail_neighbor)
        return neighbors

    def add_event(self, event: Event):
        self.events[event.id] = event

    def get_nation(self, name: str) -> Optional[Nation]:
        return self.nations.get(name)

    def get_template(self, name: str) -> Optional[UnitTemplate]:
        return self.unit_templates.get(name)

    def get_tile_garrison_strength(self, tile_id: int, nation_name: str) -> float:
        tile = self.get_tile(tile_id)
        if not tile or tile.owner != nation_name:
            return 0.0
        strength = 0.0
        for division_id in tile.garrison_division_ids:
            division = self.divisions.get(division_id)
            if division and division.nation == nation_name:
                strength += division.strength * 1.5
        return strength

    def has_nearby_garrison(self, tile_id: int, nation_name: str, radius: int = 2) -> bool:
        tile = self.get_tile(tile_id)
        if not tile:
            return False
        if any(self.divisions.get(div_id) and self.divisions[div_id].nation == nation_name for div_id in tile.garrison_division_ids):
            return True

        visited = {tile_id}
        frontier = [tile_id]
        distance = 0
        while frontier and distance < radius:
            next_frontier = []
            for current in frontier:
                for neighbor in self.get_adjacent_tiles(current):
                    if neighbor.id in visited:
                        continue
                    visited.add(neighbor.id)
                    if any(
                        self.divisions.get(div_id) and self.divisions[div_id].nation == nation_name
                        for div_id in neighbor.garrison_division_ids
                    ):
                        return True
                    next_frontier.append(neighbor.id)
            frontier = next_frontier
            distance += 1
        return False

    def register_tile_conquest(self, tile_id: int, nation_name: str):
        tile = self.get_tile(tile_id)
        if not tile:
            return
        tile.owner = nation_name
        tile.mark_conquered(self.turn)
        if nation_name in self.nations:
            nation = self.nations[nation_name]
            if tile.province_id not in nation.provinces:
                nation.add_province(tile.province_id)

    def resolve_revolts(self):
        revolt_events = []
        for tile in self.tiles.values():
            if tile.owner is None or tile.last_conquered_turn is None:
                continue
            turns_since_conquest = self.turn - tile.last_conquered_turn
            if turns_since_conquest <= 0:
                continue
            if turns_since_conquest > 5:
                tile.last_conquered_turn = None
                tile.resistance_level = 0.0
                continue

            if self.has_nearby_garrison(tile.id, tile.owner, radius=2):
                tile.reduce_resistance(0.12)
                continue

            resistance_gain = 0.04 + 0.03 * turns_since_conquest
            tile.increase_resistance(resistance_gain)
            if tile.resistance_level >= 0.65:
                revolt_message = self.trigger_revolt(tile)
                if revolt_message:
                    revolt_events.append(revolt_message)
                tile.last_conquered_turn = self.turn
                tile.resistance_level = 0.0
        return revolt_events

    def trigger_revolt(self, tile: MapTile) -> Optional[str]:
        if tile.owner is None:
            return None
        tile.civilian_factories = max(0, tile.civilian_factories - 1)
        tile.military_factories = max(0, tile.military_factories - 1)
        tile.infrastructure_level = max(1, tile.infrastructure_level - 1)
        self.spawn_militia(tile)

        takeover_chance = 0.20 + tile.resistance_level * 0.75
        if takeover_chance >= 0.85:
            previous_owner = tile.owner
            tile.owner = RESISTANCE_FACTION
            for division_id in tile.garrison_division_ids[:]:
                division = self.divisions.get(division_id)
                if division and division.nation != RESISTANCE_FACTION:
                    self.divisions.pop(division_id, None)
                    tile.garrison_division_ids.remove(division_id)
            tile.last_conquered_turn = self.turn
            tile.resistance_level = 0.0
            return f"{tile.name} has fallen into revolt and is now controlled by rebels."

        return f"{tile.name} erupted in revolt, damaging infrastructure and spawning militia."

    def spawn_militia(self, tile: MapTile):
        militia_division_id = max(self.divisions.keys(), default=0) + 1
        militia_name = f"{tile.name} Militia"
        militia_division = Division(
            id=militia_division_id,
            name=militia_name,
            nation=RESISTANCE_FACTION,
            template_name="Militia",
            location=tile.id,
            strength=0.6,
            organization=0.35,
            experience=0.0,
        )
        self.add_division(militia_division)
        tile.garrison_division_ids.append(militia_division_id)

    def resolve_tile_revolt_outcome(self, tile_id: int) -> Optional[str]:
        tile = self.get_tile(tile_id)
        if not tile or tile.owner is None:
            return None
        if not tile.has_active_resistance():
            return None
        if self.has_nearby_garrison(tile.id, tile.owner, radius=2):
            tile.reduce_resistance(0.08)
            return None
        tile.increase_resistance(0.05)
        if tile.resistance_level >= 0.7:
            tile.owner = RESISTANCE_FACTION
            tile.civilian_factories = max(0, tile.civilian_factories - 1)
            tile.military_factories = max(0, tile.military_factories - 1)
            tile.infrastructure_level = max(1, tile.infrastructure_level - 1)
            tile.last_conquered_turn = self.turn
            tile.resistance_level = 0.0
            self.spawn_militia(tile)
            return f"{tile.name} has fallen into revolt and is now controlled by rebels."
        return None

    def add_production_order(self, order: ProductionOrder):
        nation = self.nations.get(order.nation)
        tile = self.get_tile(order.location)
        if not nation or not tile or tile.owner != nation.name:
            return

        template = self.get_template(order.template_name) if order.template_name else None
        if order.order_type == ProductionOrderType.DIVISION:
            if not template or not tile.can_produce_units() or order.assigned_factories > tile.military_factories:
                return
            if template.unit_type in {UnitType.MARINES, UnitType.MOUNTAIN_INFANTRY, UnitType.JUNGLE_INFANTRY}:
                research_name = {
                    UnitType.MARINES: "Marines",
                    UnitType.MOUNTAIN_INFANTRY: "Mountain Infantry",
                    UnitType.JUNGLE_INFANTRY: "Jungle Infantry",
                }[template.unit_type]
                if not nation.is_special_unit_researched(research_name):
                    return
        elif order.order_type in {ProductionOrderType.CIVILIAN_FACTORY, ProductionOrderType.MILITARY_FACTORY, ProductionOrderType.INFRASTRUCTURE, ProductionOrderType.RAILROAD, ProductionOrderType.POWER_PLANT, ProductionOrderType.COMMUNICATION_TOWER, ProductionOrderType.FARM}:
            if order.assigned_factories > tile.civilian_factories:
                return
            if order.order_type == ProductionOrderType.INFRASTRUCTURE and not tile.can_upgrade_infrastructure():
                return
            if order.order_type == ProductionOrderType.POWER_PLANT and not tile.can_upgrade_power_plant():
                return
            if order.order_type == ProductionOrderType.COMMUNICATION_TOWER and not tile.can_upgrade_communication_tower():
                return
            if order.order_type == ProductionOrderType.FARM and not tile.can_upgrade_farm():
                return
            if order.order_type == ProductionOrderType.POWER_PLANT and order.assigned_factories > 3 - tile.power_plants:
                return
            if order.order_type == ProductionOrderType.COMMUNICATION_TOWER and order.assigned_factories > 3 - tile.communication_tower_level:
                return
            if order.order_type == ProductionOrderType.FARM and order.assigned_factories > 3 - tile.farms:
                return
            if order.order_type == ProductionOrderType.RAILROAD:
                target_tile = self.get_tile(order.target_location) if order.target_location is not None else None
                if not target_tile or target_tile.owner != nation.name or not tile.is_adjacent(target_tile.id) or tile.has_rail_connection(target_tile.id):
                    return

        if order.order_type == ProductionOrderType.DIVISION:
            modifier = self.manpower_production_modifier(nation)
            order.total_turns = int(math.ceil(self.production_time(template, order.battalion_composition, order.assigned_factories, nation.tech_level, tile) * modifier))
        elif order.order_type == ProductionOrderType.CIVILIAN_FACTORY:
            order.total_turns = self.production_time_civilian_factory(order.assigned_factories, nation.tech_level)
        elif order.order_type == ProductionOrderType.MILITARY_FACTORY:
            order.total_turns = self.production_time_military_factory(order.assigned_factories, nation.tech_level)
        elif order.order_type == ProductionOrderType.RAILROAD:
            target_tile = self.get_tile(order.target_location) if order.target_location is not None else None
            if not target_tile or target_tile.owner != nation.name or not tile.is_adjacent(target_tile.id):
                return
            order.total_turns = self.production_time_railroad(order.assigned_factories, tile, nation.tech_level)
        elif order.order_type == ProductionOrderType.POWER_PLANT:
            order.total_turns = self.production_time_power_plant(order.assigned_factories, tile, nation.tech_level)
        elif order.order_type == ProductionOrderType.COMMUNICATION_TOWER:
            order.total_turns = self.production_time_communication_tower(order.assigned_factories, tile, nation.tech_level)
        elif order.order_type == ProductionOrderType.FARM:
            order.total_turns = self.production_time_farm(order.assigned_factories, tile, nation.tech_level)
        elif order.order_type == ProductionOrderType.ADVANCED_RESEARCH_LAB:
            order.total_turns = self.production_time_research_lab(order.assigned_factories, tile, nation.tech_level)
        else:
            order.total_turns = self.production_time_infrastructure(order.assigned_factories, tile, nation.tech_level)

        order.remaining_turns = order.total_turns
        nation.production_queue.append(order)

    def queue_production_turn(self, nation_name: str):
        nation = self.nations.get(nation_name)
        if not nation:
            return

        available_tile_military_factories: Dict[int, int] = {
            tile.id: tile.military_factories for tile in self.tiles.values() if tile.owner == nation_name
        }
        available_tile_civilian_factories: Dict[int, int] = {
            tile.id: tile.civilian_factories for tile in self.tiles.values() if tile.owner == nation_name
        }

        for order in list(nation.production_queue):
            if order.is_complete():
                continue

            tile = self.get_tile(order.location)
            if not tile or tile.owner != nation_name:
                continue

            if order.order_type == ProductionOrderType.DIVISION:
                if order.assigned_factories > available_tile_military_factories.get(tile.id, 0):
                    continue
                template = self.get_template(order.template_name)
                if not template:
                    continue
                cost = self.production_cost_per_turn(order, template)
            elif order.order_type == ProductionOrderType.CIVILIAN_FACTORY:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_civilian_factory(order.assigned_factories)
            elif order.order_type == ProductionOrderType.MILITARY_FACTORY:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_military_factory(order.assigned_factories)
            elif order.order_type == ProductionOrderType.RAILROAD:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_railroad(order.assigned_factories)
            elif order.order_type == ProductionOrderType.POWER_PLANT:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_power_plant(order.assigned_factories)
            elif order.order_type == ProductionOrderType.COMMUNICATION_TOWER:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_communication_tower(order.assigned_factories)
            elif order.order_type == ProductionOrderType.FARM:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_farm(order.assigned_factories)
            elif order.order_type == ProductionOrderType.ADVANCED_RESEARCH_LAB:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_research_lab(order.assigned_factories)
            else:
                if order.assigned_factories > available_tile_civilian_factories.get(tile.id, 0):
                    continue
                cost = self.production_cost_infrastructure(order.assigned_factories, tile)

            if self.consume_production_resources(nation, cost):
                if order.order_type == ProductionOrderType.DIVISION:
                    available_tile_military_factories[tile.id] -= order.assigned_factories
                else:
                    available_tile_civilian_factories[tile.id] -= order.assigned_factories

                order.remaining_turns = max(0, order.remaining_turns - 1)
                if order.is_complete():
                    if order.order_type == ProductionOrderType.DIVISION:
                        division_id = max(self.divisions.keys(), default=0) + 1
                        division = Division(
                            id=division_id,
                            name=order.division_name,
                            nation=order.nation,
                            template_name=order.template_name,
                            location=order.location,
                            battalion_composition=order.battalion_composition,
                            strength=0.5,
                            organization=0.4,
                            experience=0.0,
                        )
                        self.add_division(division)
                        army = next((a for a in self.armies.values() if a.nation == nation.name and a.location == order.location), None)
                        if army:
                            army.add_division(division_id)
                        tile.garrison_division_ids.append(division_id)
                    elif order.order_type == ProductionOrderType.CIVILIAN_FACTORY:
                        tile.civilian_factories += 1
                    elif order.order_type == ProductionOrderType.MILITARY_FACTORY:
                        tile.military_factories += 1
                    elif order.order_type == ProductionOrderType.RAILROAD:
                        target_tile = self.get_tile(order.target_location) if order.target_location is not None else None
                        if target_tile:
                            tile.rail_level = min(tile.rail_max_level, tile.rail_level + order.assigned_factories)
                            target_tile.rail_level = min(target_tile.rail_max_level, target_tile.rail_level + order.assigned_factories)
                            self.add_rail_connection(tile.id, target_tile.id)
                    elif order.order_type == ProductionOrderType.POWER_PLANT:
                        tile.upgrade_power_plant(order.assigned_factories)
                    elif order.order_type == ProductionOrderType.COMMUNICATION_TOWER:
                        tile.upgrade_communication_tower(order.assigned_factories)
                    elif order.order_type == ProductionOrderType.FARM:
                        tile.upgrade_farm(order.assigned_factories)
                    elif order.order_type == ProductionOrderType.ADVANCED_RESEARCH_LAB:
                        tile.upgrade_research_lab(order.assigned_factories)
                    else:
                        tile.upgrade_infrastructure(order.assigned_factories)
                    nation.production_queue.remove(order)

    def estimate_build_effort(self, template: UnitTemplate, battalion_composition: Dict[str, int]) -> float:
        base_effort = (
            template.manpower_cost * 0.015
            + template.steel_cost * 2.0
            + template.oil_cost * 2.5
            + template.support_slots * 5.0
            + template.base_breakthrough * 1.0
            + template.base_organization * 0.75
        )
        battalion_points = 0.0
        for battalion_type, count in battalion_composition.items():
            multiplier = 1.0
            if battalion_type == "Armor":
                multiplier = 3.0
            elif battalion_type in {"Mechanized", "Motorized"}:
                multiplier = 2.5
            elif battalion_type == "Artillery":
                multiplier = 2.0
            elif battalion_type == "Airborne":
                multiplier = 2.8
            elif battalion_type in {"Engineers", "HQ"}:
                multiplier = 1.2
            battalion_points += count * multiplier * 8.0
        return max(8.0, base_effort + battalion_points)

    def production_time(self, template: UnitTemplate, battalion_composition: Dict[str, int], factories: int, tech_level: int, tile: MapTile) -> int:
        build_effort = self.estimate_build_effort(template, battalion_composition)
        tile_bonus = 1.0 + tile.infrastructure_level * 0.05
        factory_power = factories * (12.0 + tech_level * 1.5) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_time_civilian_factory(self, factories: int, tech_level: int) -> int:
        build_effort = 40.0 + factories * 5.0
        factory_power = factories * (10.0 + tech_level * 1.2)
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_time_military_factory(self, factories: int, tech_level: int) -> int:
        build_effort = 60.0 + factories * 8.0
        factory_power = factories * (9.0 + tech_level * 1.0)
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_cost(self, template: UnitTemplate, battalion_composition: Dict[str, int]) -> Dict[str, int]:
        base_cost = {
            "money": template.money_cost,
            "manpower": template.manpower_cost,
            "steel": template.steel_cost,
            "oil": template.oil_cost,
            "mechanical_parts": template.mechanical_parts_cost,
            "rubber": template.rubber_cost,
            "computer_chips": template.computer_chips_cost,
        }
        for battalion_type, count in battalion_composition.items():
            if battalion_type == "Infantry":
                base_cost["manpower"] += count * 1200
                base_cost["money"] += count * 400
            elif battalion_type == "Armor":
                base_cost["manpower"] += count * 1800
                base_cost["steel"] += count * 28
                base_cost["oil"] += count * 12
                base_cost["money"] += count * 1200
            elif battalion_type in {"Mechanized", "Motorized"}:
                base_cost["manpower"] += count * 1400
                base_cost["steel"] += count * 18
                base_cost["oil"] += count * 8
                base_cost["mechanical_parts"] += count * 12
                base_cost["rubber"] += count * 8
                base_cost["money"] += count * 1000
            elif battalion_type == "Artillery":
                base_cost["manpower"] += count * 900
                base_cost["steel"] += count * 10
                base_cost["oil"] += count * 3
                base_cost["mechanical_parts"] += count * 6
                base_cost["money"] += count * 700
            elif battalion_type == "Airborne":
                base_cost["manpower"] += count * 1600
                base_cost["steel"] += count * 10
                base_cost["oil"] += count * 5
                base_cost["mechanical_parts"] += count * 10
                base_cost["computer_chips"] += count * 4
                base_cost["money"] += count * 1200
            else:
                base_cost["manpower"] += count * 1000
                base_cost["steel"] += count * 6
                base_cost["oil"] += count * 3
                base_cost["money"] += count * 500
        return base_cost

    def production_cost_per_turn(self, order: ProductionOrder, template: UnitTemplate) -> Dict[str, int]:
        total_cost = self.production_cost(template, order.battalion_composition)
        return {
            resource: int(math.ceil(value / max(1, order.total_turns)))
            for resource, value in total_cost.items()
        }

    def production_cost_civilian_factory(self, factories: int) -> Dict[str, int]:
        return {
            "money": 6000 * factories,
            "manpower": 5000 * factories,
            "steel": 30 * factories,
            "oil": 5 * factories,
            "mechanical_parts": 8 * factories,
            "computer_chips": 2 * factories,
        }

    def production_cost_military_factory(self, factories: int) -> Dict[str, int]:
        return {
            "money": 8000 * factories,
            "manpower": 8000 * factories,
            "steel": 40 * factories,
            "oil": 10 * factories,
            "mechanical_parts": 12 * factories,
            "rubber": 6 * factories,
        }

    def production_cost_railroad(self, factories: int) -> Dict[str, int]:
        return {
            "money": 3500 * factories,
            "manpower": 4000 * factories,
            "steel": 25 * factories,
            "oil": 4 * factories,
            "mechanical_parts": 6 * factories,
        }

    def production_time_railroad(self, factories: int, tile: MapTile, tech_level: int) -> int:
        build_effort = 30.0 + (tile.rail_max_level - tile.rail_level) * 12.0
        tile_bonus = 1.0 + tile.infrastructure_level * 0.04
        factory_power = factories * (9.0 + tech_level * 1.2) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_cost_power_plant(self, factories: int) -> Dict[str, int]:
        return {
            "money": 5000 * factories,
            "manpower": 3000 * factories,
            "steel": 35 * factories,
            "oil": 8 * factories,
            "mechanical_parts": 12 * factories,
            "computer_chips": 6 * factories,
        }

    def production_cost_communication_tower(self, factories: int) -> Dict[str, int]:
        return {
            "money": 4500 * factories,
            "manpower": 1800 * factories,
            "steel": 20 * factories,
            "oil": 4 * factories,
            "mechanical_parts": 10 * factories,
            "computer_chips": 8 * factories,
        }

    def production_cost_farm(self, factories: int) -> Dict[str, int]:
        return {
            "money": 3000 * factories,
            "manpower": 1200 * factories,
            "steel": 10 * factories,
            "oil": 2 * factories,
            "mechanical_parts": 6 * factories,
            "food": 0,
        }

    def production_cost_research_lab(self, factories: int) -> Dict[str, int]:
        return {
            "money": 7000 * factories,
            "manpower": 2500 * factories,
            "steel": 18 * factories,
            "oil": 5 * factories,
            "mechanical_parts": 15 * factories,
            "computer_chips": 5 * factories,
        }

    def production_time_research_lab(self, factories: int, tile: MapTile, tech_level: int) -> int:
        build_effort = 28.0 + factories * 9.0
        tile_bonus = 1.0 + tile.infrastructure_level * 0.03
        factory_power = factories * (8.0 + tech_level * 1.1) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_time_power_plant(self, factories: int, tile: MapTile, tech_level: int) -> int:
        build_effort = 22.0 + (3 - tile.power_plants) * 10.0
        tile_bonus = 1.0 + tile.infrastructure_level * 0.03
        factory_power = factories * (8.0 + tech_level * 1.0) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_time_communication_tower(self, factories: int, tile: MapTile, tech_level: int) -> int:
        build_effort = 18.0 + max(0, 2 - tile.communication_tower_level) * 8.0
        tile_bonus = 1.0 + tile.infrastructure_level * 0.02
        factory_power = factories * (7.0 + tech_level * 0.9) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_time_farm(self, factories: int, tile: MapTile, tech_level: int) -> int:
        build_effort = 16.0 + max(0, 4 - tile.farms) * 6.0
        tile_bonus = 1.0 + tile.infrastructure_level * 0.02
        factory_power = factories * (7.0 + tech_level * 0.8) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_time_infrastructure(self, factories: int, tile: MapTile, tech_level: int) -> int:
        build_effort = 20.0 + (tile.max_infrastructure - tile.infrastructure_level) * 8.0
        tile_bonus = 1.0 + tech_level * 0.05
        factory_power = factories * (8.0 + tech_level * 1.0) * tile_bonus
        return max(1, int(math.ceil(build_effort / max(1.0, factory_power))))

    def production_cost_infrastructure(self, factories: int, tile: MapTile) -> Dict[str, int]:
        upgrade_points = min(factories, tile.max_infrastructure - tile.infrastructure_level)
        return {
            "money": 2500 * upgrade_points,
            "manpower": 2000 * factories,
            "steel": 15 * factories,
            "oil": 2 * factories,
        }

    def consume_production_resources(self, nation: Nation, cost: Dict[str, int]) -> bool:
        for resource, amount in cost.items():
            if nation.resources.get(resource, 0) < amount:
                return False

        for resource, amount in cost.items():
            if amount > 0:
                nation.resources[resource] = nation.resources.get(resource, 0) - amount
        return True

    def purchase_resources(self, buyer_name: str, seller_name: str, offered_money: int, resources: Dict[str, int]) -> bool:
        buyer = self.nations.get(buyer_name)
        seller = self.nations.get(seller_name)
        if not buyer or not seller:
            return False
        if buyer.resources.get("money", 0) < offered_money:
            return False

        for resource, amount in resources.items():
            if resource == "money":
                continue
            buyer.resources[resource] = buyer.resources.get(resource, 0) + amount

        buyer.resources["money"] -= offered_money
        seller.resources["money"] = seller.resources.get("money", 0) + offered_money
        return True

    def upgrade_tile_building(self, nation_name: str, tile_id: int, cost: Dict[str, int], building_type: str, amount: int = 1) -> bool:
        nation = self.nations.get(nation_name)
        tile = self.get_tile(tile_id)
        if not nation or not tile or tile.owner != nation_name:
            return False
        if not self.consume_production_resources(nation, cost):
            return False

        if building_type == "power_plant":
            tile.add_power_plant(amount)
        elif building_type == "communication_tower":
            tile.add_communication_tower(amount)
        elif building_type == "farm":
            tile.add_farm(amount)
        else:
            return False

        return True

    def move_army(self, army_id: int, target_tile_id: int, require_adjacent: bool = True, movement_points: Optional[int] = None):
        army = self.armies.get(army_id)
        target_tile = self.tiles.get(target_tile_id)
        if not army or not target_tile:
            return
        if require_adjacent and not self.are_tiles_adjacent(army.location, target_tile_id):
            return
        cost = target_tile.effective_movement_cost()
        if movement_points is not None and cost > movement_points:
            return
        army.location = target_tile_id
        for division_id in army.division_ids:
            division = self.divisions.get(division_id)
            if division:
                division.location = target_tile_id

    def calculate_tile_defense_modifier(self, tile_id: int) -> float:
        tile = self.get_tile(tile_id)
        if not tile:
            return 0.0
        return tile.defense_bonus + tile.infrastructure_level * 0.02

    def calculate_nation_supply_capacity(self, nation_name: str) -> int:
        nation = self.nations.get(nation_name)
        if not nation:
            return 0
        return sum(tile.supply_capacity() + tile.rail_supply_bonus() for tile in self.tiles.values() if tile.owner == nation_name)

    def get_supply_base_tiles(self, nation_name: str) -> List[MapTile]:
        nation = self.nations.get(nation_name)
        if not nation:
            return []
        return [tile for tile in self.tiles.values() if tile.owner == nation_name and self.provinces.get(tile.province_id) and self.provinces[tile.province_id].name == nation.capital]

    def find_supply_route(self, tile_id: int, nation_name: str) -> Optional[List[int]]:
        start_tile = self.get_tile(tile_id)
        if not start_tile or start_tile.owner != nation_name:
            return None

        bases = self.get_supply_base_tiles(nation_name)
        if not bases:
            return None

        queue = [(start_tile.id, [start_tile.id])]
        visited = {start_tile.id}

        while queue:
            current_id, path = queue.pop(0)
            if any(base.id == current_id for base in bases):
                return path
            current_tile = self.get_tile(current_id)
            if not current_tile:
                continue
            for neighbor_id in current_tile.adjacent_tile_ids:
                if neighbor_id in visited:
                    continue
                neighbor = self.get_tile(neighbor_id)
                if not neighbor or neighbor.owner != nation_name:
                    continue
                visited.add(neighbor_id)
                queue.append((neighbor_id, path + [neighbor_id]))

        return None

    def distance_between_tiles(self, start_tile_id: int, end_tile_id: int, max_distance: int = 5) -> Optional[int]:
        if start_tile_id == end_tile_id:
            return 0
        start_tile = self.get_tile(start_tile_id)
        end_tile = self.get_tile(end_tile_id)
        if not start_tile or not end_tile:
            return None

        queue = [(start_tile_id, 0)]
        visited = {start_tile_id}
        while queue:
            current_id, distance = queue.pop(0)
            if distance >= max_distance:
                continue
            for neighbor in self.get_adjacent_tiles(current_id):
                if neighbor.id in visited:
                    continue
                visited.add(neighbor.id)
                if neighbor.id == end_tile_id:
                    return distance + 1
                queue.append((neighbor.id, distance + 1))
        return None

    def calculate_tile_communication_strength(self, tile_id: int) -> float:
        target_tile = self.get_tile(tile_id)
        if not target_tile:
            return 0.0

        total_strength = 0.0
        for origin_tile in self.tiles.values():
            if origin_tile.communication_tower_level <= 0:
                continue
            distance = self.distance_between_tiles(tile_id, origin_tile.id, max_distance=5)
            if distance is None or distance > 5:
                continue
            spread_factor = max(0.0, 1.0 - (distance / 5.0))
            total_strength += origin_tile.communication_bonus() * spread_factor
        return min(total_strength, 0.5)

    def calculate_special_unit_environment_bonus(self, tile_id: int, division_id: int) -> Dict[str, float]:
        tile = self.get_tile(tile_id)
        division = self.divisions.get(division_id)
        if not tile or not division:
            return {"movement": 0.0, "communication": 0.0}

        template = self.unit_templates.get(division.template_name)
        if not template:
            return {"movement": 0.0, "communication": 0.0}

        movement_bonus = 0.0
        communication_bonus = 0.0
        terrain = tile.terrain_type.lower()
        if template.unit_type == UnitType.MARINES and "coastal" in terrain:
            movement_bonus = 0.12
            communication_bonus = 0.08
        elif template.unit_type == UnitType.MOUNTAIN_INFANTRY and "mountain" in terrain:
            movement_bonus = 0.16
            communication_bonus = 0.10
        elif template.unit_type == UnitType.JUNGLE_INFANTRY and "jungle" in terrain:
            movement_bonus = 0.14
            communication_bonus = 0.09

        return {"movement": movement_bonus, "communication": communication_bonus}

    def calculate_army_supply_status(self, army_id: int) -> Dict[str, float]:
        army = self.armies.get(army_id)
        if not army:
            return {"supply_factor": 0.0, "notes": "No army."}
        tile = self.get_tile(army.location)
        if not tile:
            return {"supply_factor": 0.0, "notes": "No tile."}

        route = self.find_supply_route(tile.id, army.nation)
        supply_factor = 1.0
        notes = []
        if tile.is_frontline:
            supply_factor -= 0.10
            notes.append("frontline supply pressure")
        if tile.is_supply_limited():
            supply_factor -= 0.10
            notes.append("low infrastructure")
        if route is None:
            supply_factor = 0.5
            notes.append("supply line cut")
        elif len(route) > 4:
            supply_factor -= 0.10
            notes.append("long supply line")
        if tile.rail_level > 0:
            supply_factor += 0.05
            notes.append("rail supply boost")

        supply_factor = max(0.5, supply_factor)
        return {"supply_factor": supply_factor, "notes": ", ".join(notes) or "normal supply"}

    def resolve_combat(self, attacker_army_id: int, defender_army_id: int, target_tile_id: Optional[int] = None) -> str:
        attacker = self.armies.get(attacker_army_id)
        defender = self.armies.get(defender_army_id)
        if not attacker or not defender:
            return "Invalid attacker or defender."

        if target_tile_id is None:
            target_tile_id = defender.location

        tile = self.get_tile(target_tile_id)
        if not tile:
            return "Invalid combat tile."
        if not self.are_tiles_adjacent(attacker.location, target_tile_id) and attacker.location != target_tile_id:
            return "Attacker must be adjacent to the target tile."

        attacker_supply = self.calculate_army_supply_status(attacker_army_id)
        defender_supply = self.calculate_army_supply_status(defender_army_id)

        communication_bonus = self.calculate_tile_communication_strength(target_tile_id)
        attacker_nation = self.nations.get(attacker.nation)
        defender_nation = self.nations.get(defender.nation)
        attack_power = attacker.combat_power(self.divisions, self.unit_templates, offense=True, owner_nation=attacker_nation) * attacker_supply["supply_factor"] * (1.0 + communication_bonus)
        defense_power = defender.combat_power(self.divisions, self.unit_templates, offense=False, owner_nation=defender_nation) * defender_supply["supply_factor"]
        if defender_nation:
            defense_power *= 1.0 + defender_nation.body_armor_defense_bonus()
        defense_power *= 1.0 + self.calculate_tile_defense_modifier(target_tile_id)
        if attack_power <= 0 or defense_power <= 0:
            return "One side has no combat power."

        attacker_loss_ratio = defense_power / (attack_power + defense_power)
        defender_loss_ratio = attack_power / (attack_power + defense_power)

        for division_id in attacker.division_ids[:]:
            division = self.divisions.get(division_id)
            if not division:
                continue
            division.strength = max(0.0, division.strength - division.strength * attacker_loss_ratio * 0.15)
            division.organization = max(0.0, division.organization - division.organization * attacker_loss_ratio * 0.10)
            if division.strength < 0.2:
                attacker.remove_division(division_id)
                self.divisions.pop(division_id, None)
                if division_id in target_tile.garrison_division_ids:
                    target_tile.garrison_division_ids.remove(division_id)

        for division_id in defender.division_ids[:]:
            division = self.divisions.get(division_id)
            if not division:
                continue
            division.strength = max(0.0, division.strength - division.strength * defender_loss_ratio * 0.15)
            division.organization = max(0.0, division.organization - division.organization * defender_loss_ratio * 0.10)
            if division.strength < 0.2:
                defender.remove_division(division_id)
                self.divisions.pop(division_id, None)
                if division_id in target_tile.garrison_division_ids:
                    target_tile.garrison_division_ids.remove(division_id)

        winner = "attacker" if attack_power > defense_power else "defender"
        return (
            f"Combat on {tile.name}: attacker_power={attack_power:.1f}, defender_power={defense_power:.1f}, "
            f"attacker_losses={attacker_loss_ratio:.2f}, defender_losses={defender_loss_ratio:.2f}, winner={winner}."
        )

    def calculate_tile_movement_cost(self, source_tile_id: int, target_tile_id: int) -> Optional[int]:
        if not self.are_tiles_adjacent(source_tile_id, target_tile_id):
            return None
        target_tile = self.get_tile(target_tile_id)
        return target_tile.effective_movement_cost() if target_tile else None

    def get_supply_neighbors(self, tile_id: int, nation_name: str) -> List[MapTile]:
        tile = self.get_tile(tile_id)
        if not tile:
            return []
        neighbors = []
        for neighbor in self.get_adjacent_tiles(tile_id):
            if neighbor.owner == nation_name:
                neighbors.append(neighbor)
        for rail_neighbor in self.get_rail_connected_tiles(tile_id):
            if rail_neighbor.owner == nation_name and rail_neighbor not in neighbors:
                neighbors.append(rail_neighbor)
        return neighbors

    def find_supply_route(self, tile_id: int, nation_name: str) -> Optional[List[int]]:
        start_tile = self.get_tile(tile_id)
        if not start_tile or start_tile.owner != nation_name:
            return None

        bases = self.get_supply_base_tiles(nation_name)
        if not bases:
            return None

        queue = [(start_tile.id, [start_tile.id])]
        visited = {start_tile.id}

        while queue:
            current_id, path = queue.pop(0)
            if any(base.id == current_id for base in bases):
                return path
            for neighbor in self.get_supply_neighbors(current_id, nation_name):
                if neighbor.id in visited:
                    continue
                visited.add(neighbor.id)
                queue.append((neighbor.id, path + [neighbor.id]))

        return None

    def is_frontline_tile(self, tile_id: int) -> bool:
        tile = self.get_tile(tile_id)
        if not tile or not tile.owner:
            return False

        for adj in self.get_adjacent_tiles(tile_id):
            if adj.owner and adj.owner != tile.owner:
                return True
            for division_id in adj.garrison_division_ids:
                division = self.divisions.get(division_id)
                if division and division.nation != tile.owner:
                    return True

        for division_id in tile.garrison_division_ids:
            division = self.divisions.get(division_id)
            if division and division.nation != tile.owner:
                return True

        return False

    def update_frontline_zones(self):
        for tile in self.tiles.values():
            tile.is_frontline = self.is_frontline_tile(tile.id)

    def get_frontline_tiles(self, nation_name: str) -> List[MapTile]:
        return [tile for tile in self.tiles.values() if tile.owner == nation_name and tile.is_frontline]

    def frontline_summary(self, nation_name: str) -> str:
        frontline_tiles = self.get_frontline_tiles(nation_name)
        if not frontline_tiles:
            return f"{nation_name} has no frontline tiles."
        names = ", ".join(tile.name for tile in frontline_tiles)
        return f"{nation_name} frontline tiles: {names}."

    def calculate_resource_output(self, nation_name: str) -> Dict[str, int]:
        nation = self.nations.get(nation_name)
        output = {
            "money": 0,
            "manpower": 0,
            "steel": 0,
            "oil": 0,
            "food": 0,
            "power": 0,
            "mechanical_parts": 0,
            "rubber": 0,
            "computer_chips": 0,
            "breakthrough_points": 0,
            "civilian_factories": 0,
            "military_factories": 0,
        }
        if nation:
            for province_id in nation.provinces:
                province = self.provinces.get(province_id)
                if not province:
                    continue
                for resource, value in province.resources.items():
                    output[resource] = output.get(resource, 0) + value
            for tile in self.tiles.values():
                if tile.owner == nation_name:
                    for resource, value in tile.resources.items():
                        output[resource] = output.get(resource, 0) + value
                    output["civilian_factories"] += tile.civilian_factories
                    output["military_factories"] += tile.military_factories
                    output["breakthrough_points"] += tile.breakthrough_output()
                    output["power"] += tile.power_output()
                    output["food"] += tile.food_output()
        return output

    def status_summary(self) -> str:
        lines = [f"Turn {self.turn}"]
        for nation in self.nations.values():
            army_count = len([army for army in self.armies.values() if army.nation == nation.name])
            division_count = len([div for div in self.divisions.values() if div.nation == nation.name])
            queue_size = nation.queue_length()
            breakthrough_points = nation.resources.get("breakthrough_points", 0)
            armor_profile = nation.body_armor_profile()
            rifle_profile = nation.infantry_rifle_profile()
            lines.append(
                f"{nation.name}: provinces={len(nation.provinces)}, armies={army_count}, divisions={division_count}, queue={queue_size}, stability={nation.stability:.2f}, war_support={nation.war_support:.2f}, tech={nation.tech_level}, breakthrough={breakthrough_points}, body_armor={armor_profile}, rifles={rifle_profile}"
            )
            lines.append(f"  {nation.ideology_research_tree_summary()}")
        return "\n".join(lines)

    def production_summary(self, nation_name: str) -> str:
        nation = self.nations.get(nation_name)
        if not nation:
            return f"Nation {nation_name} not found."

        lines = [f"Production queue for {nation_name}:"]
        if not nation.production_queue:
            return "\n".join(lines + ["  (empty)"])

        for order in nation.production_queue:
            template_name = order.template_name or "N/A"
            tile = self.get_tile(order.location)
            location_name = tile.name if tile else str(order.location)
            target_name = ""
            if order.target_location is not None:
                target_tile = self.get_tile(order.target_location)
                target_name = f" -> {target_tile.name if target_tile else order.target_location}"
            lines.append(
                f"  - [{order.order_type.value}] {order.division_name} | template={template_name} | factories={order.assigned_factories} | remaining={order.remaining_turns}/{order.total_turns} | location={location_name}{target_name}"
            )
        return "\n".join(lines)

    def start_turn(self):
        self.turn += 1
        revolt_reports = self.resolve_revolts()
        for report in revolt_reports:
            print(report)
        for nation_name in self.nations:
            self.collect_nation_resources(nation_name)
            self.queue_production_turn(nation_name)

    def collect_nation_resources(self, nation_name: str):
        nation = self.nations.get(nation_name)
        if not nation:
            return

        resource_output = self.calculate_resource_output(nation_name)
        money_gain = sum(
            tile.civilian_factories * 30 + tile.power_plants * 12 + tile.communication_tower_level * 10 + tile.farms * 8 + tile.factory_money_bonus()
            for tile in self.tiles.values() if tile.owner == nation_name
        )
        for resource, amount in resource_output.items():
            if resource in {"civilian_factories", "military_factories"}:
                continue
            nation.resources[resource] = nation.resources.get(resource, 0) + amount
        nation.resources["money"] = nation.resources.get("money", 0) + money_gain

    def manpower_production_modifier(self, nation: Nation) -> float:
        manpower = nation.resources.get("manpower", 0)
        if manpower >= 120:
            return 1.0
        if manpower >= 90:
            return 1.1
        if manpower >= 60:
            return 1.25
        if manpower >= 30:
            return 1.5
        return 2.0


def create_sample_game() -> GameState:
    state = GameState()

    state.add_province(Province(id=1, name="Washington D.C.", region=Region.NORTH_AMERICA, owner="USA", infrastructure=5, resources={"manpower": 20, "steel": 10, "oil": 5, "food": 8, "power": 5, "mechanical_parts": 3, "rubber": 2, "computer_chips": 1}))
    state.add_province(Province(id=2, name="Berlin", region=Region.EUROPE, owner="Germany", infrastructure=5, resources={"manpower": 18, "steel": 12, "oil": 4, "food": 7, "power": 6, "mechanical_parts": 4, "rubber": 3, "computer_chips": 2}))
    state.add_province(Province(id=3, name="Moscow", region=Region.EUROPE, owner="USSR", infrastructure=4, resources={"manpower": 25, "steel": 8, "oil": 10, "food": 10, "power": 3, "mechanical_parts": 2, "rubber": 1, "computer_chips": 0}))

    state.add_nation(Nation(name="USA", ideology="Democratic", capital="Washington D.C.", provinces=[1]))
    state.add_nation(Nation(name="Germany", ideology="Fascist", capital="Berlin", provinces=[2], war_support=0.80))
    state.add_nation(Nation(name="USSR", ideology="Communist", capital="Moscow", provinces=[3], stability=0.80))

    state.add_unit_template(UnitTemplate(
        name="Infantry Division",
        unit_type=UnitType.INFANTRY,
        base_attack=10.0,
        base_defense=12.0,
        base_breakthrough=5.0,
        base_organization=8.0,
        speed=15,
        supply_use=1.0,
        manpower_cost=12000,
        steel_cost=10,
        oil_cost=2,
        mechanical_parts_cost=2,
        rubber_cost=1,
        computer_chips_cost=0,
        support_slots=2,
        description="A balanced infantry division with support attachments.",
    ))
    state.add_unit_template(UnitTemplate(
        name="Armored Division",
        unit_type=UnitType.ARMOR,
        base_attack=18.0,
        base_defense=10.0,
        base_breakthrough=16.0,
        base_organization=7.0,
        speed=30,
        supply_use=2.0,
        manpower_cost=18000,
        steel_cost=25,
        oil_cost=15,
        mechanical_parts_cost=30,
        rubber_cost=12,
        computer_chips_cost=4,
        support_slots=3,
        description="Heavy armor formation optimized for breakthroughs.",
    ))
    state.add_unit_template(UnitTemplate(
        name="Motorized Rifle Division",
        unit_type=UnitType.MECHANIZED,
        base_attack=12.0,
        base_defense=11.0,
        base_breakthrough=8.0,
        base_organization=9.0,
        speed=22,
        supply_use=1.5,
        manpower_cost=14000,
        steel_cost=15,
        oil_cost=8,
        mechanical_parts_cost=18,
        rubber_cost=10,
        computer_chips_cost=2,
        support_slots=3,
        description="Mechanized infantry with improved mobility.",
    ))
    state.add_unit_template(UnitTemplate(
        name="Militia",
        unit_type=UnitType.INFANTRY,
        base_attack=6.0,
        base_defense=7.0,
        base_breakthrough=3.0,
        base_organization=5.0,
        speed=10,
        supply_use=0.8,
        manpower_cost=5000,
        steel_cost=2,
        oil_cost=1,
        mechanical_parts_cost=1,
        rubber_cost=0,
        computer_chips_cost=0,
        support_slots=1,
        description="Improvised local militia formed from revolting populations.",
    ))
    state.add_unit_template(UnitTemplate(
        name="Marine Division",
        unit_type=UnitType.MARINES,
        base_attack=13.0,
        base_defense=11.0,
        base_breakthrough=7.0,
        base_organization=8.5,
        speed=18,
        supply_use=1.1,
        manpower_cost=14000,
        steel_cost=12,
        oil_cost=4,
        mechanical_parts_cost=4,
        rubber_cost=2,
        computer_chips_cost=1,
        support_slots=2,
        description="Amphibious infantry optimized for coastal operations.",
    ))
    state.add_unit_template(UnitTemplate(
        name="Mountain Infantry Division",
        unit_type=UnitType.MOUNTAIN_INFANTRY,
        base_attack=11.0,
        base_defense=13.0,
        base_breakthrough=6.0,
        base_organization=8.0,
        speed=17,
        supply_use=1.0,
        manpower_cost=13000,
        steel_cost=10,
        oil_cost=3,
        mechanical_parts_cost=3,
        rubber_cost=2,
        computer_chips_cost=1,
        support_slots=2,
        description="High-altitude infantry with strong mountain mobility.",
    ))
    state.add_unit_template(UnitTemplate(
        name="Jungle Infantry Division",
        unit_type=UnitType.JUNGLE_INFANTRY,
        base_attack=11.5,
        base_defense=12.0,
        base_breakthrough=6.5,
        base_organization=8.0,
        speed=16,
        supply_use=1.0,
        manpower_cost=12500,
        steel_cost=10,
        oil_cost=3,
        mechanical_parts_cost=3,
        rubber_cost=2,
        computer_chips_cost=1,
        support_slots=2,
        description="Dense terrain infantry optimized for jungle operations.",
    ))

    state.add_tile(MapTile(
        id=1,
        name="Washington Metro",
        province_id=1,
        region=Region.NORTH_AMERICA,
        owner="USA",
        infrastructure_level=5,
        civilian_factories=3,
        military_factories=2,
        fertile_soil=True,
        resources={"manpower": 10, "steel": 5, "oil": 2, "food": 4, "power": 2, "mechanical_parts": 1, "rubber": 1, "computer_chips": 1},
        terrain_type="Plains",
        movement_cost=1,
        defense_bonus=0.05,
        rail_level=1,
    ))
    state.add_tile(MapTile(
        id=2,
        name="Berlin Industrial Zone",
        province_id=2,
        region=Region.EUROPE,
        owner="Germany",
        infrastructure_level=5,
        civilian_factories=2,
        military_factories=3,
        rich_oil_fields=True,
        resources={"manpower": 8, "steel": 6, "oil": 1, "food": 3, "power": 3, "mechanical_parts": 2, "rubber": 2, "computer_chips": 2},
        terrain_type="Urban",
        movement_cost=2,
        defense_bonus=0.10,
        rail_level=2,
    ))
    state.add_tile(MapTile(
        id=3,
        name="Moscow Defense Hub",
        province_id=3,
        region=Region.EUROPE,
        owner="USSR",
        infrastructure_level=4,
        civilian_factories=2,
        military_factories=2,
        high_ground=True,
        resources={"manpower": 12, "steel": 4, "oil": 3, "food": 5, "power": 1, "mechanical_parts": 1, "rubber": 0, "computer_chips": 0},
        terrain_type="Forest",
        movement_cost=3,
        defense_bonus=0.15,
        rail_level=1,
    ))
    state.add_tile(MapTile(
        id=4,
        name="Washington Rail Junction",
        province_id=1,
        region=Region.NORTH_AMERICA,
        owner="USA",
        infrastructure_level=3,
        civilian_factories=1,
        military_factories=0,
        resources={"manpower": 5, "steel": 3, "oil": 1, "food": 2, "power": 1, "mechanical_parts": 1, "rubber": 1, "computer_chips": 0},
        terrain_type="Plains",
        movement_cost=1,
        defense_bonus=0.02,
        rail_level=0,
    ))

    state.connect_tiles(1, 2)
    state.connect_tiles(2, 3)
    state.connect_tiles(1, 4)

    state.add_production_order(ProductionOrder(
        id=4,
        nation="USA",
        order_type=ProductionOrderType.RAILROAD,
        division_name="North-East Rail Link",
        template_name=None,
        location=1,
        target_location=4,
        assigned_factories=1,
    ))

    state.add_division(Division(
        id=1,
        name="1st Infantry Division",
        nation="USA",
        template_name="Infantry Division",
        location=1,
        battalion_composition={"Infantry": 6, "Artillery": 2, "Engineers": 1},
        strength=0.85,
        organization=0.70,
        experience=0.15,
    ))
    state.add_division(Division(
        id=2,
        name="7th Panzer",
        nation="Germany",
        template_name="Armored Division",
        location=2,
        battalion_composition={"Armor": 4, "Mechanized": 3, "Engineers": 1},
        strength=0.90,
        organization=0.75,
        experience=0.30,
    ))
    state.add_division(Division(
        id=3,
        name="5th Guards",
        nation="USSR",
        template_name="Motorized Rifle Division",
        location=3,
        battalion_composition={"Infantry": 5, "Motorized": 2, "Artillery": 2},
        strength=0.80,
        organization=0.65,
        experience=0.20,
    ))

    state.add_army(Army(id=1, name="First Army Group", nation="USA", location=1, division_ids=[1], command_bonus=0.05))
    state.add_army(Army(id=2, name="Heer Group", nation="Germany", location=2, division_ids=[2], command_bonus=0.08))
    state.add_army(Army(id=3, name="Western Front HQ", nation="USSR", location=3, division_ids=[3], command_bonus=0.06))

    state.add_production_order(ProductionOrder(
        id=1,
        nation="USA",
        order_type=ProductionOrderType.DIVISION,
        division_name="2nd Infantry Division",
        template_name="Infantry Division",
        location=1,
        battalion_composition={"Infantry": 6, "Artillery": 2, "Engineers": 1},
        assigned_factories=1,
    ))

    state.add_production_order(ProductionOrder(
        id=2,
        nation="USA",
        order_type=ProductionOrderType.CIVILIAN_FACTORY,
        division_name="Civilian Factory Build",
        template_name=None,
        location=1,
        assigned_factories=1,
    ))

    state.add_production_order(ProductionOrder(
        id=3,
        nation="USA",
        order_type=ProductionOrderType.INFRASTRUCTURE,
        division_name="Washington Infrastructure Upgrade",
        template_name=None,
        location=1,
        assigned_factories=1,
    ))

    state.add_event(Event(id=1, title="Economic Boom", description="Industrial production surges for a major power.", impact={"civilian_factories": 2}, triggered=False))
    state.add_event(Event(id=2, title="Border Skirmish", description="A minor conflict erupts on the frontier.", impact={"war_support": 0.05}, triggered=False))

    state.update_frontline_zones()
    return state


if __name__ == "__main__":
    game = create_sample_game()
    print(game.status_summary())
