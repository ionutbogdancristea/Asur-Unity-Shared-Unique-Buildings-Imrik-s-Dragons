-- Asur Unity: Imrik's dragons as Regiments of Renown for High Elf factions.
-- Runs once per campaign (also works when added to an existing save).

local factions = {
	"wh2_dlc15_hef_imrik",
	"wh2_main_hef_eataine",
	"wh2_main_hef_avelorn",
	"wh2_main_hef_nagarythe",
	"wh2_main_hef_order_of_loremasters",
	"wh2_main_hef_yvresse",
};

local dragons = { "black", "forest", "moon", "star", "sun" };

local function asur_unity_add_dragon_rors()
	if cm:get_saved_value("asur_unity_dragon_rors_added") then return end;

	for _, faction_key in ipairs(factions) do
		local faction = cm:get_faction(faction_key);
		if faction and not faction:is_null_interface() then
			for _, colour in ipairs(dragons) do
				local unit = "asur_unity_hef_mon_" .. colour .. "_dragon_imrik_ror";
				local group = unit;
				-- pool, count, replenish chance, max units, max replenish/turn, faction/subculture/tech restriction, partial replenish, merc group
				cm:add_unit_to_faction_mercenary_pool(faction, unit, "renown", 1, 100, 1, 0.1, "", "", "", true, group);
				out("ASUR UNITY: added " .. unit .. " RoR to " .. faction_key);
			end;
		end;
	end;

	cm:set_saved_value("asur_unity_dragon_rors_added", true);
end;

cm:add_first_tick_callback(function() asur_unity_add_dragon_rors() end);
