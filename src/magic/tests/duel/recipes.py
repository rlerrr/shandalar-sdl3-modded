"""Reviewed, deliberately narrow Oracle-to-behavior recipes. No engine handlers.

Versioned declarations expand at build time; unsupported text fails closed.
The registry supplies identity only. Costs come from Oracle; explicit parameters
can describe a reviewed component of a more complex spell.
"""
import re
from collections import Counter

VERSION = 1
COLORS = {"B": 1, "U": 2, "G": 3, "R": 4, "W": 5}
WORDS = {"a": 1, "two": 2, "three": 3, "four": 4}
# Independently authored extensions share one narrow dispatcher contract.
# Imports stay lazy so an unrelated worker never loads unfinished modules.
EXTENSION_MODULES = {
    "planeswalker_entry_damage": "planeswalker_entry_damage_recipes",
    "noncreature_counter_destinations": "noncreature_counter_destinations_recipes",
    "creature_exile_power": "creature_exile_power_recipes",
    "conditional_stats_control": "conditional_stats_control_recipes",
    "land_play_limits": "land_play_limits_recipes",
    "hybrid_counter_payment": "hybrid_counter_payment_recipes",
    "front_face_zones": "front_face_zones_recipes",
    "saga_first_chapter": "saga_first_chapter_recipes",
    "uncounterable_spells": "uncounterable_spells_recipes",
    "variable_creature_entry": "variable_creature_entry_recipes",
    "creature_counter_destinations": "creature_counter_destinations_recipes",
    "creature_toughness_thresholds": "creature_toughness_thresholds_recipes",
    "permanent_removal_timing": "permanent_removal_timing_recipes",
    "single_target_responses": "single_target_responses_recipes",
    "tap_ability_access": "tap_ability_access_recipes",
    "combat_keyword_removal": "combat_keyword_removal_recipes",
    "flying_interactions": "flying_interactions_recipes",
    "evasion_and_damage": "evasion_and_damage_recipes",
    "single_keyword_combat": "single_keyword_combat_recipes",
    'growth_counter_spell': 'growth_counter_spell_recipes',
    'counterspell_extension': 'counterspell_extension_recipes',
    'edict_spell': 'edict_recipes',
    'growth_counter_activation': 'growth_counter_activation_recipes',
    'reanimation': 'reanimation_recipes',
    'token_trigger_creation': 'token_trigger_creation_recipes',
    'prevention': 'prevention_recipes',
    'tap_spell': 'tap_spell_recipes',
    'token_spell_extension': 'token_spell_extension_recipes',
    'etb_removal_extension': 'etb_removal_extension_recipes',
    'graveyard_recovery_extension': 'graveyard_recovery_extension_recipes',
    'damage_spell_extension': 'damage_spell_extension_recipes',
    'discard_spell_extension': 'discard_spell_extension_recipes',
    'life_spell_extension': 'life_spell_extension_recipes',
    'aura_keyword_extension': 'aura_keyword_extension_recipes',
    'tribal_static_extension': 'tribal_static_extension_recipes',
    'graveyard_exile': 'graveyard_exile_recipes',
    'mana_spell_extension': 'mana_spell_extension_recipes',
    'entry_value_extension': 'entry_value_extension_recipes',
    'static_effect_extension': 'static_effect_extension_recipes',
    'combat_value_trigger': 'combat_value_trigger_recipes',
    'attack_value_trigger': 'attack_value_trigger_recipes',
    'death_value_trigger': 'death_value_trigger_recipes',
    'death_recurrence': 'death_recurrence_recipes',
    'cast_value_trigger': 'cast_value_trigger_recipes',
    'entry_trigger_value': 'entry_trigger_value_recipes',
    'permanent_value_activation': 'permanent_value_activation_recipes',
    'activated_token_creation': 'activated_token_creation_recipes',
    'draw_value_trigger': 'draw_value_trigger_recipes',
    'death_counter_trigger': 'death_counter_trigger_recipes',
    'battalion_trigger': 'battalion_trigger_recipes',
    'entry_tutor_trigger': 'entry_tutor_trigger_recipes',
    'return_saboteur_trigger': 'return_saboteur_trigger_recipes',
    'charge_counter_activation': 'charge_counter_activation_recipes',
    'death_counter_extended': 'death_counter_extended_recipes',
    'entry_land_tutor': 'entry_land_tutor_recipes',
    'cast_untap_trigger': 'cast_untap_trigger_recipes',
    'mentor_attack_counter': 'mentor_attack_counter_recipes',
    'combat_library_prefix': 'combat_library_prefix_recipes',
    'attack_team_reward': 'attack_team_reward_recipes',
    'combat_targeted_removal': 'combat_targeted_removal_recipes',
    'cast_extort_trigger': 'cast_extort_trigger_recipes',
    'permanent_plus1_activation': 'permanent_plus1_activation_recipes',
    'entry_tap_trigger': 'entry_tap_trigger_recipes',
    'death_self_destination': 'death_self_destination_recipes',
    'upkeep_value_trigger': 'upkeep_value_trigger_recipes',
    'storm_effect': 'storm_effect_recipes',
    'death_target_effect': 'death_target_effect_recipes',
    'entry_linked_exile': 'entry_linked_exile_recipes',
    'block_damage_destruction': 'block_damage_destruction_recipes',
    'activated_temporary_pt': 'activated_temporary_pt_recipes',
    'upkeep_permanent_count': 'upkeep_permanent_count_recipes',
    'death_player_value': 'death_player_value_recipes',
    'entry_own_return': 'entry_own_return_recipes',
    'cast_temporary_stat_trigger': 'cast_temporary_stat_trigger_recipes',
    'activated_temporary_modifier': 'activated_temporary_modifier_recipes',
    'block_stat_trigger': 'block_stat_trigger_recipes',
    'upkeep_hand_value': 'upkeep_hand_value_recipes',
    'entry_aura_freeze': 'entry_aura_freeze_recipes',
    'cast_counter_engine': 'cast_counter_engine_recipes',
    'death_library_tutor': 'death_library_tutor_recipes',
    'cast_reload_tap_activation': 'cast_reload_tap_activation_recipes',
    'upkeep_controlled_return': 'upkeep_controlled_return_recipes',
    'aura_restriction': 'aura_restriction_recipes',
    'death_paid_value': 'death_paid_value_recipes',
    'conditional_blocking_legality': 'conditional_blocking_legality_recipes',
    'printed_tap_mana_activation': 'printed_tap_mana_activation_recipes',
    'upkeep_echo_payment': 'upkeep_echo_payment_recipes',
    'cast_conjunctive_base_stat': 'cast_conjunctive_base_stat_recipes',
    'paid_unblockability_activation': 'paid_unblockability_activation_recipes',
    'aura_mana_enhancement': 'aura_mana_enhancement_recipes',
    'counted_tap_mana_activation': 'counted_tap_mana_activation_recipes',
    'death_modular_transfer': 'death_modular_transfer_recipes',
    'cascade_spell_effect': 'cascade_spell_effect_recipes',
    'death_modular_composition': 'death_modular_composition_recipes',
    'unblockability_composition': 'unblockability_composition_recipes',
    'countdown_counter_lifecycle': 'countdown_counter_lifecycle_recipes',
    'counter_condition_recurrence': 'counter_condition_recurrence_recipes',
    'cumulative_upkeep_payment': 'cumulative_upkeep_payment_recipes',
    'combat_flanking_composition': 'combat_flanking_composition_recipes',
    'recurrence_entry_upkeep': 'recurrence_entry_upkeep_recipes',
    'sacrifice_damage_activation': 'sacrifice_damage_activation_recipes',
    'graveyard_library_top': 'graveyard_library_top_recipes',
    'targeted_damage_defense': 'targeted_damage_defense_recipes',
    'global_untap_restriction': 'global_untap_restriction_recipes',
    'targeted_self_sacrifice': 'targeted_self_sacrifice_recipes',
    'landfall_self_change': 'landfall_self_change_recipes',
    'tapped_source_untap_lock': 'tapped_source_untap_lock_recipes',
    'cycle_discard_self_reward': 'cycle_discard_self_reward_recipes',
    'death_triggered_edict': 'death_triggered_edict_recipes',
    'combat_wide_fog': 'combat_wide_fog_recipes',
    'becomes_tapped_trigger': 'becomes_tapped_trigger_recipes',
    'gempalm_tribal_cycling': 'gempalm_tribal_cycling_recipes',
    'chosen_color_protection': 'chosen_color_protection_recipes',
    'landfall_quest_expedition': 'landfall_quest_expedition_recipes',
    'death_fixed_token_creation': 'death_fixed_token_creation_recipes',
    'own_end_step_state_trigger': 'own_end_step_state_trigger_recipes',
    'gated_tap_draw': 'gated_tap_draw_recipes',
    'flashback_spell_lifecycle': 'flashback_spell_lifecycle_recipes',
    'land_type_mana_scope': 'land_type_mana_scope_recipes',
    'attachment_combat_draw': 'attachment_combat_draw_recipes',
    'conditional_combat_prevention': 'conditional_combat_prevention_recipes',
    'each_end_step_history_trigger': 'each_end_step_history_trigger_recipes',
    'threshold_pain_land': 'threshold_pain_land_recipes',
    'ring_equipment_upkeep': 'ring_equipment_upkeep_recipes',
    'entry_mana_creature': 'entry_mana_creature_recipes',
    'hand_reveal_dual_land': 'hand_reveal_dual_land_recipes',
    'staff_magus_cast_land_life': 'staff_magus_cast_land_life_recipes',
    'aura_entry_draw': 'aura_entry_draw_recipes',
    'guild_locket': 'guild_locket_recipes',
    'medallion_cast_cost_reduction': 'medallion_cast_cost_reduction_recipes',
    'vivid_land_mana': 'vivid_land_mana_recipes',
    'egg_mana_draw': 'egg_mana_draw_recipes',
    'entry_explore': 'entry_explore_recipes',
    'optional_combat_damage_bypass': 'optional_combat_damage_bypass_recipes',
    'dual_mana_artifact_animation': 'dual_mana_artifact_animation_recipes',
    'borderpost_alternate_cast': 'borderpost_alternate_cast_recipes',
    'spellbomb_death_draw': 'spellbomb_death_draw_recipes',
    'ward_color_protection': 'ward_color_protection_recipes',
    'scarab_color_aura': 'scarab_color_aura_recipes',
    'dash_creature': 'dash_creature_recipes',
    'visions_typed_return_land': 'visions_typed_return_land_recipes',
    'power_based_self_damage': 'power_based_self_damage_recipes',
    'depletion_dual_land': 'depletion_dual_land_recipes',
    'storage_counter_land': 'storage_counter_land_recipes',
    'distinct_creature_stat_modifiers': 'distinct_creature_stat_modifiers_recipes',
    'required_block_creature': 'required_block_creature_recipes',
    'required_attack_creature': 'required_attack_creature_recipes',
    'unleash_creature': 'unleash_creature_recipes',
    'morph_creature': 'morph_creature_recipes',
    'spell_or_permanent_recolor': 'spell_or_permanent_recolor_recipes',
    'multi_creature_recolor': 'multi_creature_recolor_recipes',
    'bestow_stat_aura': 'bestow_stat_aura_recipes',
    'cannot_attack_or_block_alone': 'cannot_attack_or_block_alone_recipes',
    'evolve_creature': 'evolve_creature_recipes',
    'haste_end_step_return': 'haste_end_step_return_recipes',
    'additional_blocker': 'additional_blocker_recipes',
    'artifact_affinity': 'artifact_affinity_recipes',
    'one_turn_attack_creature': 'one_turn_attack_creature_recipes',
    'divided_damage_spell': 'divided_damage_spell_recipes',
    'bloodrush_creature': 'bloodrush_creature_recipes',
    'ally_entry_counter': 'ally_entry_counter_recipes',
    'must_block_creature_spell': 'must_block_creature_spell_recipes',
    'upkeep_pay_or_sacrifice_creature': 'upkeep_pay_or_sacrifice_creature_recipes',
    'global_land_mana_multiplier': 'global_land_mana_multiplier_recipes',
    'extra_turn_spell': 'extra_turn_spell_recipes',
    'phase_untap_creature': 'phase_untap_creature_recipes',
    'global_attack_tax': 'global_attack_tax_recipes',
    'buyback_spell': 'buyback_spell_recipes',
    'constellation_entry_spell': 'constellation_entry_spell_recipes',
    'soulbond_creature': 'soulbond_creature_recipes',
    'grant_upkeep_sacrifice': 'grant_upkeep_sacrifice_recipes',
    'metalcraft_artifact': 'metalcraft_artifact_recipes',
    'player_hexproof': 'player_hexproof_recipes',
    'combat_damage_draw': 'combat_damage_draw_recipes',
    'laccolith_creature': 'laccolith_creature_recipes',
    'land_from_hand': 'land_from_hand_recipes',
    'morph_turn_up_target': 'morph_turn_up_target_recipes',
    'morph_with_keywords': 'morph_with_keywords_recipes',
    'clash_whole_cards': 'clash_whole_cards_recipes',
    'treasure_entry': 'treasure_entry_recipes',
    'blocked_discard': 'blocked_discard_recipes',
    'land_entry_payment': 'land_entry_payment_recipes',
    'morph_turn_up_team': 'morph_turn_up_team_recipes',
    'morph_turn_up_tokens': 'morph_turn_up_tokens_recipes',
    'morph_turn_up_zones': 'morph_turn_up_zones_recipes',
    'morph_turn_up_resources': 'morph_turn_up_resources_recipes',
    'damage_loot_creatures': 'damage_loot_creatures_recipes',
    'land_type_affinity': 'land_type_affinity_recipes',
    'zero_cost_creature': 'zero_cost_creature_recipes',
    'megamorph_dragon_counters': 'megamorph_dragon_counters_recipes',
    'megamorph_keyword_creatures': 'megamorph_keyword_creatures_recipes',
    'megamorph_target_effects': 'megamorph_target_effects_recipes',
    'megamorph_zone_effects': 'megamorph_zone_effects_recipes',
    'morph_alternate_payments': 'morph_alternate_payments_recipes',
    'attack_tap_creatures': 'attack_tap_creatures_recipes',
    'play_own_exile_effects': 'play_own_exile_effects_recipes',
    'aura_granted_damage': 'aura_granted_damage_recipes',
    'entry_discard_payment': 'entry_discard_payment_recipes',
    'artifact_discount_composition': 'artifact_discount_composition_recipes',
    'pending_spell_composition': 'pending_spell_composition_recipes',
    'morph_additional_effects': 'morph_additional_effects_recipes',
    'instant_switch_stats': 'instant_switch_stats_recipes',
    'counted_battlefield_damage': 'counted_battlefield_damage_recipes',
    'block_restriction_spells': 'block_restriction_spells_recipes',
    'tapped_duration_artifacts': 'tapped_duration_artifacts_recipes',
    'temporary_x_power_instants': 'temporary_x_power_instants_recipes',
    'own_exile_specializations': 'own_exile_specializations_recipes',
    'additional_damage_auras': 'additional_damage_auras_recipes',
    'static_aura_stats': 'static_aura_stats_recipes',
    'counted_damage_composition': 'counted_damage_composition_recipes',
    'same_name_sweep': 'same_name_sweep_recipes',
    'upkeep_life_tap': 'upkeep_life_tap_recipes',
    'creature_cast_attack_gates': 'creature_cast_attack_gates_recipes',
    'living_weapon_equipment': 'living_weapon_equipment_recipes',
    'top_library_selection': 'top_library_selection_recipes',
    'targeted_evasion_spells': 'targeted_evasion_spells_recipes',
    'spell_named_exile': 'spell_named_exile_recipes',
    'activated_unblockability': 'activated_unblockability_recipes',
    'block_damage_trigger': 'block_damage_trigger_recipes',
    'pending_spell_morph': 'pending_spell_morph_recipes',
    'targeted_rebound': 'targeted_rebound_recipes',
    'detain_effects': 'detain_effects_recipes',
    'entry_target_unblockability': 'entry_target_unblockability_recipes',
    'untargeted_rebound': 'untargeted_rebound_recipes',
    'opponent_exile_permissions': 'opponent_exile_permissions_recipes',
    'attack_damage_triggers': 'attack_damage_triggers_recipes',
    'multi_type_discounts': 'multi_type_discounts_recipes',
    'creature_entry_sacrifices': 'creature_entry_sacrifices_recipes',
    'chosen_type_effects': 'chosen_type_effects_recipes',
    'graveyard_recursion_triggers': 'graveyard_recursion_triggers_recipes',
    'exploit_entry_effects': 'exploit_entry_effects_recipes',
    'graveyard_return_cost_modes': 'graveyard_return_cost_modes_recipes',
    'nonhand_cast_rewards': 'nonhand_cast_rewards_recipes',
    'typed_cast_reducers': 'typed_cast_reducers_recipes',
    'loyalty_library_effects': 'loyalty_library_effects_recipes',
    'vehicle_crew_combat': 'vehicle_crew_combat_recipes',
    'graveyard_reanimation_permissions': 'graveyard_reanimation_permissions_recipes',
    'morph_faceup_activated': 'morph_faceup_activated_recipes',
    'uncounterable_creature_casts': 'uncounterable_creature_casts_recipes',
    'vehicle_triggered_crew': 'vehicle_triggered_crew_recipes',
    'morph_combat_riders': 'morph_combat_riders_recipes',
    'uncounterable_spell_permissions': 'uncounterable_spell_permissions_recipes',
    'monument_cast_rewards': 'monument_cast_rewards_recipes',
    'entry_reanimate_rewards': 'entry_reanimate_rewards_recipes',
    'devour_entry_rewards': 'devour_entry_rewards_recipes',
    'vehicle_crew_utility': 'vehicle_crew_utility_recipes',
    'devour_permanent_rewards': 'devour_permanent_rewards_recipes',
    'reanimation_additional_riders': 'reanimation_additional_riders_recipes',
    'fixed_generic_cast_reducers': 'fixed_generic_cast_reducers_recipes',
    'morph_battlefield_riders': 'morph_battlefield_riders_recipes',
    'cast_reducers_with_riders': 'cast_reducers_with_riders_recipes',
    'spore_upkeep_riders': 'spore_upkeep_riders_recipes',
    'monarch_entry_riders': 'monarch_entry_riders_recipes',
    'strive_target_rewards': 'strive_target_rewards_recipes',
    'required_attack_combat_riders': 'required_attack_combat_riders_recipes',
    'vehicle_specialized_riders': 'vehicle_specialized_riders_recipes',
    'next_upkeep_cantrip_riders': 'next_upkeep_cantrip_riders_recipes',
    'werewolf_spell_history': 'werewolf_spell_history_recipes',
    'level_keyword_combat': 'level_keyword_combat_recipes',
    'level_activated_riders': 'level_activated_riders_recipes',
    'level_resource_riders': 'level_resource_riders_recipes',
    'level_upper_combat_riders': 'level_upper_combat_riders_recipes',
    'next_upkeep_cantrip_additional_riders': 'next_upkeep_cantrip_additional_riders_recipes',
    'alternate_zone_cast_additional_riders': 'alternate_zone_cast_additional_riders_recipes',
    'heroic_basic_riders': 'heroic_basic_riders_recipes',
    'heroic_target_control_riders': 'heroic_target_control_riders_recipes',
    'heroic_counter_riders': 'heroic_counter_riders_recipes',
    'heroic_composition_riders': 'heroic_composition_riders_recipes',
    'seeded_coin_riders': 'seeded_coin_riders_recipes',
    'infect_combat_riders': 'infect_combat_riders_recipes',
    'devoid_colorless_activations': 'devoid_colorless_activations_recipes',
    'devoid_opponent_exile_costs': 'devoid_opponent_exile_costs_recipes',
    'devoid_scions_and_sacrifice': 'devoid_scions_and_sacrifice_recipes',
    'devoid_cast_and_control': 'devoid_cast_and_control_recipes',
    'devoid_cast_payments_and_targets': 'devoid_cast_payments_and_targets_recipes',
    'devoid_zone_and_spell_choices': 'devoid_zone_and_spell_choices_recipes',
    'cast_spirit_or_arcane_riders': 'cast_spirit_or_arcane_riders_recipes',
    'cast_instant_or_sorcery_riders': 'cast_instant_or_sorcery_riders_recipes',
    'cast_noncreature_riders': 'cast_noncreature_riders_recipes',
    'cast_creature_riders': 'cast_creature_riders_recipes',
    'cast_spell_color_riders': 'cast_spell_color_riders_recipes',
    'activated_graveyard_returns_to_hand': 'activated_graveyard_returns_to_hand_recipes',
    'landfall_land_type_riders': 'landfall_land_type_riders_recipes',
    'landfall_tokens_and_mana': 'landfall_tokens_and_mana_recipes',
    'landfall_modal_retreats': 'landfall_modal_retreats_recipes',
    'landfall_combat_and_animation': 'landfall_combat_and_animation_recipes',
    'landfall_control_and_recovery': 'landfall_control_and_recovery_recipes',
    'landfall_targets_and_payment': 'landfall_targets_and_payment_recipes',
    'kicker_targeted_entry': 'kicker_targeted_entry_recipes',
    'kicker_tokens_and_copies': 'kicker_tokens_and_copies_recipes',
    'kicker_entry_counters': 'kicker_entry_counters_recipes',
    'kicker_multikicker_counters': 'kicker_multikicker_counters_recipes',
    'kicker_targeted_utility': 'kicker_targeted_utility_recipes',
    'kicker_sweepers': 'kicker_sweepers_recipes',
    'kicker_volvers': 'kicker_volvers_recipes',
    'kicker_battlemages': 'kicker_battlemages_recipes',
    'kicker_variable_and_multikicker': 'kicker_variable_and_multikicker_recipes',
    'kicker_card_flow': 'kicker_card_flow_recipes',
    'kicker_combat_and_restrictions': 'kicker_combat_and_restrictions_recipes',
    'kicker_alternate_payment_and_damage': 'kicker_alternate_payment_and_damage_recipes',
    'delirium_combat_keywords': 'delirium_combat_keywords_recipes',
    'delirium_static_stats_and_mana': 'delirium_static_stats_and_mana_recipes',
    'delirium_upkeep_and_entry': 'delirium_upkeep_and_entry_recipes',
    'delirium_activated_and_cast_costs': 'delirium_activated_and_cast_costs_recipes',
    'delirium_tokens_and_board': 'delirium_tokens_and_board_recipes',
    'delirium_targeted_spells_and_aura': 'delirium_targeted_spells_and_aura_recipes',
    'threshold_combat_static': 'threshold_combat_static_recipes',
    'threshold_combat_activated': 'threshold_combat_activated_recipes',
    'threshold_modal_activations': 'threshold_modal_activations_recipes',
    'threshold_conditional_entry': 'threshold_conditional_entry_recipes',
    'threshold_possessed_creatures': 'threshold_possessed_creatures_recipes',
    'threshold_global_effects': 'threshold_global_effects_recipes',
    'suspend_paid_countdown': 'suspend_paid_countdown_recipes',
    'suspend_creature_combat': 'suspend_creature_combat_recipes',
    'suspend_time_and_recurring_exile': 'suspend_time_and_recurring_exile_recipes',
    'suspend_variable_countdown': 'suspend_variable_countdown_recipes',
    'suspend_mass_effects': 'suspend_mass_effects_recipes',
    'suspend_entry_and_sacrifice': 'suspend_entry_and_sacrifice_recipes',
    'madness_creature_casting': 'madness_creature_casting_recipes',
    'madness_combat_triggers': 'madness_combat_triggers_recipes',
    'madness_targeted_removal': 'madness_targeted_removal_recipes',
    'madness_buffs_and_damage': 'madness_buffs_and_damage_recipes',
    'madness_variable_and_zones': 'madness_variable_and_zones_recipes',
    'madness_upkeep_and_library': 'madness_upkeep_and_library_recipes',
    'cumulative_upkeep_nonmana_payment': 'cumulative_upkeep_nonmana_payment_recipes',
    'cumulative_upkeep_alternative_and_snow': 'cumulative_upkeep_alternative_and_snow_recipes',
    'cumulative_upkeep_combat_and_auras': 'cumulative_upkeep_combat_and_auras_recipes',
    'cumulative_upkeep_phase_and_library': 'cumulative_upkeep_phase_and_library_recipes',
    'cumulative_upkeep_continuous_and_activated': 'cumulative_upkeep_continuous_and_activated_recipes',
    'cumulative_upkeep_special_payment_and_riders': 'cumulative_upkeep_special_payment_and_riders_recipes',
    'draw_step_additional_draw': 'draw_step_additional_draw_recipes',
    'draw_step_discard_and_hand_size': 'draw_step_discard_and_hand_size_recipes',
    'draw_step_replacement_and_search': 'draw_step_replacement_and_search_recipes',
    'draw_step_skip_and_trigger': 'draw_step_skip_and_trigger_recipes',
    'draw_step_damage_and_upkeep': 'draw_step_damage_and_upkeep_recipes',
    'draw_step_return_control_and_board': 'draw_step_return_control_and_board_recipes',
    'coin_flip_combat_flips': 'coin_flip_combat_flips_recipes',
    'coin_flip_upkeep_and_tokens': 'coin_flip_upkeep_and_tokens_recipes',
    'coin_flip_activated_outcomes': 'coin_flip_activated_outcomes_recipes',
    'coin_flip_repeated_flips': 'coin_flip_repeated_flips_recipes',
    'coin_flip_partner_and_recurring': 'coin_flip_partner_and_recurring_recipes',
    'coin_flip_conditional_activation': 'coin_flip_conditional_activation_recipes',
    'bestow_combined_keywords': 'bestow_combined_keywords_recipes',
    'bestow_evasion_and_blocking': 'bestow_evasion_and_blocking_recipes',
    'bestow_attack_and_damage_triggers': 'bestow_attack_and_damage_triggers_recipes',
    'bestow_dynamic_and_control': 'bestow_dynamic_and_control_recipes',
    'bestow_activated_and_tempo': 'bestow_activated_and_tempo_recipes',
    'bestow_cast_and_combat_basics': 'bestow_cast_and_combat_basics_recipes',
    'fight_targeted_spells': 'fight_targeted_spells_recipes',
    'fight_two_target_and_granted': 'fight_two_target_and_granted_recipes',
    'fight_battlefield_activations': 'fight_battlefield_activations_recipes',
    'fight_entry_fighters': 'fight_entry_fighters_recipes',
    'fight_triggered_sources': 'fight_triggered_sources_recipes',
    'fight_conditional_and_multiple': 'fight_conditional_and_multiple_recipes',
    'equipment_combat_attack_board_effects': 'equipment_combat_attack_board_effects_recipes',
    'equipment_combat_attack_land_and_library': 'equipment_combat_attack_land_and_library_recipes',
    'equipment_combat_counters_and_copies': 'equipment_combat_counters_and_copies_recipes',
    'equipment_combat_damage_board_effects': 'equipment_combat_damage_board_effects_recipes',
    'equipment_combat_sword_damage_riders': 'equipment_combat_sword_damage_riders_recipes',
    'equipment_combat_damage_hand_and_cast': 'equipment_combat_damage_hand_and_cast_recipes',
    'convoke_fixed_basics': 'convoke_fixed_basics_recipes',
    'convoke_large_and_defensive': 'convoke_large_and_defensive_recipes',
    'convoke_entry_effects': 'convoke_entry_effects_recipes',
    'convoke_prevention_and_vigilance': 'convoke_prevention_and_vigilance_recipes',
    'convoke_variable_and_choices': 'convoke_variable_and_choices_recipes',
    'convoke_held_additions': 'convoke_held_additions_recipes',
    'flash_entry_stack_control': 'flash_entry_stack_control_recipes',
    'flash_entry_spell_access_and_protection': 'flash_entry_spell_access_and_protection_recipes',
    'flash_entry_combat_and_damage': 'flash_entry_combat_and_damage_recipes',
    'flash_entry_untap_and_temporary_stats': 'flash_entry_untap_and_temporary_stats_recipes',
    'flash_entry_battlefield_targeting': 'flash_entry_battlefield_targeting_recipes',
    'flash_entry_tribal_and_team': 'flash_entry_tribal_and_team_recipes',
    'flash_remaining_rule_effects': 'flash_remaining_rule_effects_recipes',
    'flash_remaining_casting_and_counterability': 'flash_remaining_casting_and_counterability_recipes',
    'flash_remaining_auras_and_enchantments': 'flash_remaining_auras_and_enchantments_recipes',
    'flash_remaining_combat_and_activated': 'flash_remaining_combat_and_activated_recipes',
    'flash_remaining_alternate_costs_and_modes': 'flash_remaining_alternate_costs_and_modes_recipes',
    'flash_remaining_triggers_and_copy': 'flash_remaining_triggers_and_copy_recipes',
    'mill_library_spells': 'mill_library_spells_recipes',
    'mill_paid_abilities': 'mill_paid_abilities_recipes',
    'mill_upkeep_and_untap': 'mill_upkeep_and_untap_recipes',
    'mill_death_and_entry': 'mill_death_and_entry_recipes',
    'mill_recursion_and_zones': 'mill_recursion_and_zones_recipes',
    'mill_combat_and_draw': 'mill_combat_and_draw_recipes',
    'mill_remaining_phase_and_mill_triggers': 'mill_remaining_phase_and_mill_triggers_recipes',
    'mill_remaining_costs_and_grants': 'mill_remaining_costs_and_grants_recipes',
    'mill_remaining_dredge_and_graveyard': 'mill_remaining_dredge_and_graveyard_recipes',
    'mill_remaining_spells_and_modes': 'mill_remaining_spells_and_modes_recipes',
    'mill_remaining_entry_and_token_riders': 'mill_remaining_entry_and_token_riders_recipes',
    'mill_remaining_activated_and_loyalty': 'mill_remaining_activated_and_loyalty_recipes',
    'library_kinship_upkeep': 'library_kinship_upkeep_recipes',
    'library_scry_before_draw': 'library_scry_before_draw_recipes',
    'library_scry_targeted_spells': 'library_scry_targeted_spells_recipes',
    'library_scry_triggers': 'library_scry_triggers_recipes',
    'library_scry_activated_permanents': 'library_scry_activated_permanents_recipes',
    'library_scry_modes_and_riders': 'library_scry_modes_and_riders_recipes',
    'regeneration_spells_and_auras': 'regeneration_spells_and_auras_recipes',
    'regeneration_targeted_abilities': 'regeneration_targeted_abilities_recipes',
    'regeneration_costs_and_zones': 'regeneration_costs_and_zones_recipes',
    'regeneration_self_and_riders': 'regeneration_self_and_riders_recipes',
    'regeneration_conditional': 'regeneration_conditional_recipes',
    'regeneration_land_and_grants': 'regeneration_land_and_grants_recipes',
    'regeneration_follow_on_sacrifice_and_team': 'regeneration_follow_on_sacrifice_and_team_recipes',
    'regeneration_follow_on_targeted_costs': 'regeneration_follow_on_targeted_costs_recipes',
    'regeneration_follow_on_sacrifice_and_riders': 'regeneration_follow_on_sacrifice_and_riders_recipes',
    'regeneration_follow_on_self_and_riders': 'regeneration_follow_on_self_and_riders_recipes',
    'regeneration_follow_on_conditional_costs': 'regeneration_follow_on_conditional_costs_recipes',
    'regeneration_follow_on_grants_and_modes': 'regeneration_follow_on_grants_and_modes_recipes',
    'attack_trigger_stat_and_counters': 'attack_trigger_stat_and_counters_recipes',
    'attack_trigger_block_and_target': 'attack_trigger_block_and_target_recipes',
    'attack_trigger_team_keywords': 'attack_trigger_team_keywords_recipes',
    'attack_trigger_zones_and_library': 'attack_trigger_zones_and_library_recipes',
    'attack_trigger_tokens_and_combat': 'attack_trigger_tokens_and_combat_recipes',
    'attack_trigger_costs_and_damage': 'attack_trigger_costs_and_damage_recipes',
    'attack_follow_on_unblocked_modes': 'attack_follow_on_unblocked_modes_recipes',
    'attack_follow_on_sabotage_and_poison': 'attack_follow_on_sabotage_and_poison_recipes',
    'attack_follow_on_requirements_and_legality': 'attack_follow_on_requirements_and_legality_recipes',
    'attack_follow_on_counters_and_dethrone': 'attack_follow_on_counters_and_dethrone_recipes',
    'attack_follow_on_attack_riders': 'attack_follow_on_attack_riders_recipes',
    'attack_trigger_follow_on_annihilator_and_myriad': 'attack_trigger_follow_on_annihilator_and_myriad_recipes',
    'entry_trigger_tokens': 'entry_trigger_tokens_recipes',
    'entry_trigger_damage_and_tap': 'entry_trigger_damage_and_tap_recipes',
    'entry_trigger_destruction': 'entry_trigger_destruction_recipes',
    'entry_trigger_zone_movement': 'entry_trigger_zone_movement_recipes',
    'entry_trigger_life_and_counters': 'entry_trigger_life_and_counters_recipes',
    'entry_trigger_cards_and_selection': 'entry_trigger_cards_and_selection_recipes',
    'entry_follow_on_tokens': 'entry_follow_on_tokens_recipes',
    'entry_follow_on_damage_and_tap': 'entry_follow_on_damage_and_tap_recipes',
    'entry_follow_on_destruction': 'entry_follow_on_destruction_recipes',
    'entry_follow_on_zone_movement': 'entry_follow_on_zone_movement_recipes',
    'entry_follow_on_counters_and_life': 'entry_follow_on_counters_and_life_recipes',
    'entry_follow_on_cards_and_selection': 'entry_follow_on_cards_and_selection_recipes',
    'entry_rider_energy_and_mana': 'entry_rider_energy_and_mana_recipes',
    'entry_rider_control': 'entry_rider_control_recipes',
    'entry_rider_combat_modifiers': 'entry_rider_combat_modifiers_recipes',
    'entry_rider_destruction': 'entry_rider_destruction_recipes',
    'entry_rider_cards_and_selection': 'entry_rider_cards_and_selection_recipes',
    'entry_rider_zone_movement': 'entry_rider_zone_movement_recipes',
    'entry_interaction_counters': 'entry_interaction_counters_recipes',
    'entry_interaction_destruction': 'entry_interaction_destruction_recipes',
    'entry_interaction_zone_movement': 'entry_interaction_zone_movement_recipes',
    'entry_interaction_combat': 'entry_interaction_combat_recipes',
    'entry_interaction_choice_and_life': 'entry_interaction_choice_and_life_recipes',
    'entry_interaction_cards_and_selection': 'entry_interaction_cards_and_selection_recipes',
    'remaining_entry_counters_and_life': 'remaining_entry_counters_and_life_recipes',
    'remaining_entry_attachments': 'remaining_entry_attachments_recipes',
    'remaining_entry_library_and_hand': 'remaining_entry_library_and_hand_recipes',
    'remaining_entry_combat': 'remaining_entry_combat_recipes',
    'remaining_entry_zone_and_permissions': 'remaining_entry_zone_and_permissions_recipes',
    'remaining_entry_turn_and_choices': 'remaining_entry_turn_and_choices_recipes',
    'departure_tokens': 'departure_tokens_recipes',
    'departure_graveyard_and_return': 'departure_graveyard_and_return_recipes',
    'departure_linked_permanents': 'departure_linked_permanents_recipes',
    'departure_damage_and_removal': 'departure_damage_and_removal_recipes',
    'departure_resources': 'departure_resources_recipes',
    'departure_counters_and_search': 'departure_counters_and_search_recipes',
    'upkeep_tokens': 'upkeep_tokens_recipes',
    'upkeep_counters': 'upkeep_counters_recipes',
    'upkeep_payment_and_sacrifice': 'upkeep_payment_and_sacrifice_recipes',
    'upkeep_draw_and_discard': 'upkeep_draw_and_discard_recipes',
    'upkeep_damage_and_life': 'upkeep_damage_and_life_recipes',
    'upkeep_zone_movement': 'upkeep_zone_movement_recipes',
    'upkeep_followup_tokens_and_draw': 'upkeep_followup_tokens_and_draw_recipes',
    'upkeep_followup_counters': 'upkeep_followup_counters_recipes',
    'upkeep_mandatory_payments': 'upkeep_mandatory_payments_recipes',
    'upkeep_optional_and_unless': 'upkeep_optional_and_unless_recipes',
    'upkeep_followup_damage_and_life': 'upkeep_followup_damage_and_life_recipes',
    'upkeep_followup_movement_and_control': 'upkeep_followup_movement_and_control_recipes',
    'upkeep_counter_boundaries': 'upkeep_counter_boundaries_recipes',
    'maintenance_upkeep': 'maintenance_upkeep_recipes',
    'upkeep_choices_and_recursion': 'upkeep_choices_and_recursion_recipes',
    'upkeep_second_damage_and_life': 'upkeep_second_damage_and_life_recipes',
    'upkeep_control_and_selection': 'upkeep_control_and_selection_recipes',
    'upkeep_thresholds_and_global_effects': 'upkeep_thresholds_and_global_effects_recipes',
    'activated_pump_mana_self': 'activated_pump_mana_self_recipes',
    'activated_pump_sacrifice_costs': 'activated_pump_sacrifice_costs_recipes',
    'activated_pump_granted_composition': 'activated_pump_granted_composition_recipes',
    'activated_pump_tap_costs': 'activated_pump_tap_costs_recipes',
    'activated_pump_target_and_team': 'activated_pump_target_and_team_recipes',
    'activated_pump_discard_counter_costs': 'activated_pump_discard_counter_costs_recipes',
    'activated_damage_granted': 'activated_damage_granted_recipes',
    'activated_damage_tap_costs': 'activated_damage_tap_costs_recipes',
    'activated_damage_loyalty': 'activated_damage_loyalty_recipes',
    'activated_damage_resource_costs': 'activated_damage_resource_costs_recipes',
    'activated_damage_mana_lands': 'activated_damage_mana_lands_recipes',
    'activated_damage_self_sacrifice': 'activated_damage_self_sacrifice_recipes',
    'activated_pump_suspended_resource': 'activated_pump_suspended_resource_recipes',
    'activated_variable_damage': 'activated_variable_damage_recipes',
    'activated_damage_redirection': 'activated_damage_redirection_recipes',
    'activated_graveyard_reanimation': 'activated_graveyard_reanimation_recipes',
    'activated_sacrifice_draw': 'activated_sacrifice_draw_recipes',
    'activated_graveyard_retrieval': 'activated_graveyard_retrieval_recipes',
    'activated_land_animation': 'activated_land_animation_recipes',
    'activated_untap_transitions': 'activated_untap_transitions_recipes',
    'activated_bounce_transitions': 'activated_bounce_transitions_recipes',
    'activated_life_receipts': 'activated_life_receipts_recipes',
    'activated_discard_receipts': 'activated_discard_receipts_recipes',
    'activated_fixed_token_factories': 'activated_fixed_token_factories_recipes',
    'activated_library_searches': 'activated_library_searches_recipes',
    'death_event_reward_riders': 'death_event_reward_riders_recipes',
    'combat_damage_resource_riders': 'combat_damage_resource_riders_recipes',
    'entry_stat_counter_rewards': 'entry_stat_counter_rewards_recipes',
    'spellcast_value_riders': 'spellcast_value_riders_recipes',
    'attack_block_value_riders': 'attack_block_value_riders_recipes',
    'end_step_resources_and_conditions': 'end_step_resources_and_conditions_recipes',
    'spellcast_resource_transactions': 'spellcast_resource_transactions_recipes',
    'entry_resource_trigger_rewards': 'entry_resource_trigger_rewards_recipes',
    'combat_declaration_state_resources': 'combat_declaration_state_resources_recipes',
    'end_step_movement_and_ascension': 'end_step_movement_and_ascension_recipes',
    'death_trigger_zone_transitions': 'death_trigger_zone_transitions_recipes',
    'combat_damage_transition_riders': 'combat_damage_transition_riders_recipes',
    'combat_trigger_rider_composition': 'combat_trigger_rider_composition_recipes',
    'spellcast_enchantment_animation': 'spellcast_enchantment_animation_recipes',
    'entry_attachment_tap_and_token_rewards': 'entry_attachment_tap_and_token_rewards_recipes',
    'alternate_payment_spell_riders': 'alternate_payment_spell_riders_recipes',
    'modal_spell_effect_transitions': 'modal_spell_effect_transitions_recipes',
    'hand_and_library_choice_spells': 'hand_and_library_choice_spells_recipes',
    'graveyard_and_rebound_spell_payments': 'graveyard_and_rebound_spell_payments_recipes',
    'combat_defender_resource_riders': 'combat_defender_resource_riders_recipes',
    'equipment_static_combat_conditions': 'equipment_static_combat_conditions_recipes',
    'library_tutor_hand_exchange': 'library_tutor_hand_exchange_recipes',
    'entwine_modal_effects': 'entwine_modal_effects_recipes',
    'fixed_cost_mass_damage': 'fixed_cost_mass_damage_recipes',
    'graveyard_alternative_spell_payments': 'graveyard_alternative_spell_payments_recipes',
    'combat_keyword_trigger_composition': 'combat_keyword_trigger_composition_recipes',
    'equipment_attachment_and_damage_riders': 'equipment_attachment_and_damage_riders_recipes',
    'named_zone_exile_spells': 'named_zone_exile_spells_recipes',
    'modal_selected_effect_sets': 'modal_selected_effect_sets_recipes',
    'mass_destruction_conditions': 'mass_destruction_conditions_recipes',
    'spell_additional_payment_effects': 'spell_additional_payment_effects_recipes',
    'exert_attack_rider_composition': 'exert_attack_rider_composition_recipes',
    'aura_conditional_stats_and_keywords': 'aura_conditional_stats_and_keywords_recipes',
    'hand_draw_exchange_spells': 'hand_draw_exchange_spells_recipes',
    'modal_single_effect_boundaries': 'modal_single_effect_boundaries_recipes',
    'mass_owner_hand_return': 'mass_owner_hand_return_recipes',
    'discard_x_spell_payments': 'discard_x_spell_payments_recipes',
    'combat_history_cast_riders': 'combat_history_cast_riders_recipes',
    'aura_damage_and_lifecycle_riders': 'aura_damage_and_lifecycle_riders_recipes',
    'counted_draw_effect_spells': 'counted_draw_effect_spells_recipes',
    'targeted_permanent_return_spells': 'targeted_permanent_return_spells_recipes',
    'mass_temporary_creature_modifiers': 'mass_temporary_creature_modifiers_recipes',
    'overload_battlefield_spell_payments': 'overload_battlefield_spell_payments_recipes',
    'battlefield_departure_history_riders': 'battlefield_departure_history_riders_recipes',
    'aura_upkeep_and_tap_receipts': 'aura_upkeep_and_tap_receipts_recipes',
    'hand_counted_stat_effects': 'hand_counted_stat_effects_recipes',
    'revealed_library_permanent_entry': 'revealed_library_permanent_entry_recipes',
    'two_creature_temporary_modifiers': 'two_creature_temporary_modifiers_recipes',
    'splice_arcane_spell_payments': 'splice_arcane_spell_payments_recipes',
    'inspired_untap_reward_composition': 'inspired_untap_reward_composition_recipes',
    'aura_control_and_recipient_riders': 'aura_control_and_recipient_riders_recipes',
    'hand_reveal_counted_effects': 'hand_reveal_counted_effects_recipes',
    'library_prefix_ordering_spells': 'library_prefix_ordering_spells_recipes',
    'targeted_creature_cantrip_riders': 'targeted_creature_cantrip_riders_recipes',
    'encoded_cipher_spell_casting': 'encoded_cipher_spell_casting_recipes',
    'monstrous_activation_rider_composition': 'monstrous_activation_rider_composition_recipes',
    'aura_combat_keywords_and_evasion': 'aura_combat_keywords_and_evasion_recipes',
    'library_reveal_until_effects': 'library_reveal_until_effects_recipes',
    'library_opponent_partition_choices': 'library_opponent_partition_choices_recipes',
    'immediate_targeted_blink_spells': 'immediate_targeted_blink_spells_recipes',
    'replicate_spell_payments': 'replicate_spell_payments_recipes',
    'damage_received_reward_composition': 'damage_received_reward_composition_recipes',
    'aura_recipient_color_conditions': 'aura_recipient_color_conditions_recipes',
    'draw_replacement_and_reveal_riders': 'draw_replacement_and_reveal_riders_recipes',
    'damage_and_card_flow_spells': 'damage_and_card_flow_spells_recipes',
    'next_end_step_blink_spells': 'next_end_step_blink_spells_recipes',
    'buyback_remaining_compositions': 'buyback_remaining_compositions_recipes',
    'targeting_reaction_composition': 'targeting_reaction_composition_recipes',
    'aura_granted_tap_receipts': 'aura_granted_tap_receipts_recipes',
    'discard_event_payoff_riders': 'discard_event_payoff_riders_recipes',
    'proliferate_counter_transitions': 'proliferate_counter_transitions_recipes',
    'graveyard_hand_selection_spells': 'graveyard_hand_selection_spells_recipes',
    'sacrifice_reduced_creature_payments': 'sacrifice_reduced_creature_payments_recipes',
    'spent_color_counter_composition': 'spent_color_counter_composition_recipes',
    'aura_base_stats_and_animation': 'aura_base_stats_and_animation_recipes',
    'activated_draw_selection_riders': 'activated_draw_selection_riders_recipes',
    'domain_land_type_riders': 'domain_land_type_riders_recipes',
    'graveyard_library_shuffle_spells': 'graveyard_library_shuffle_spells_recipes',
    'improvise_paid_creature_and_grant_riders': 'improvise_paid_creature_and_grant_riders_recipes',
    'combat_damage_counter_history_riders': 'combat_damage_counter_history_riders_recipes',
    'aura_life_and_card_trigger_receipts': 'aura_life_and_card_trigger_receipts_recipes',
    'discard_cost_and_choice_spells': 'discard_cost_and_choice_spells_recipes',
    'changeling_type_layer_riders': 'changeling_type_layer_riders_recipes',
    'graveyard_permanent_return_spells': 'graveyard_permanent_return_spells_recipes',
    'dash_creature_payment_riders': 'dash_creature_payment_riders_recipes',
    'rally_ally_entry_combat_composition': 'rally_ally_entry_combat_composition_recipes',
    'player_aura_static_rule_receipts': 'player_aura_static_rule_receipts_recipes',
    'maximum_hand_size_static_riders': 'maximum_hand_size_static_riders_recipes',
    'creature_base_characteristic_overrides': 'creature_base_characteristic_overrides_recipes',
    'extort_payment_and_permanent_riders': 'extort_payment_and_permanent_riders_recipes',
    'hand_nonmana_creature_alternative_payments': 'hand_nonmana_creature_alternative_payments_recipes',
    'landwalk_suppression_combat_riders': 'landwalk_suppression_combat_riders_recipes',
    'equipment_alternative_attachment_costs': 'equipment_alternative_attachment_costs_recipes',
    'delayed_upkeep_draw_riders': 'delayed_upkeep_draw_riders_recipes',
    'creature_power_directed_damage_spells': 'creature_power_directed_damage_spells_recipes',
    'temporary_reanimation_timing_spells': 'temporary_reanimation_timing_spells_recipes',
    'global_spell_alternative_payments': 'global_spell_alternative_payments_recipes',
    'skulk_combat_rider_composition': 'skulk_combat_rider_composition_recipes',
    'equipment_granted_tap_ability_receipts': 'equipment_granted_tap_ability_receipts_recipes',
    'hand_exile_exchange_riders': 'hand_exile_exchange_riders_recipes',
    'permanent_control_exchange_spells': 'permanent_control_exchange_spells_recipes',
    'counted_damage_life_spells': 'counted_damage_life_spells_recipes',
    'self_zone_creature_cast_payments': 'self_zone_creature_cast_payments_recipes',
    'single_blocker_counter_composition': 'single_blocker_counter_composition_recipes',
    'permanent_land_type_receipts': 'permanent_land_type_receipts_recipes',
    'typed_hand_reveal_cast_riders': 'typed_hand_reveal_cast_riders_recipes',
    'permanent_control_acquisition_spells': 'permanent_control_acquisition_spells_recipes',
    'public_count_damage_spells': 'public_count_damage_spells_recipes',
    'public_state_creature_cost_reductions': 'public_state_creature_cost_reductions_recipes',
    'conditional_defender_attack_composition': 'conditional_defender_attack_composition_recipes',
    'attachment_team_modifiers': 'attachment_team_modifiers_recipes',
    'transmute_library_exchange_riders': 'transmute_library_exchange_riders_recipes',
    'temporary_control_spell_riders': 'temporary_control_spell_riders_recipes',
    'public_count_life_receipt_spells': 'public_count_life_receipt_spells_recipes',
    'conditional_global_spell_cost_modifiers': 'conditional_global_spell_cost_modifiers_recipes',
    'conditional_attack_block_composition': 'conditional_attack_block_composition_recipes',
    'attachment_count_and_type_receipts': 'attachment_count_and_type_receipts_recipes',
    'activated_top_library_reordering': 'activated_top_library_reordering_recipes',
    'instant_sorcery_copy_effects': 'instant_sorcery_copy_effects_recipes',
    'targeted_destruction_resource_spells': 'targeted_destruction_resource_spells_recipes',
    'devotion_chroma_public_scaling': 'devotion_chroma_public_scaling_recipes',
    'conditional_attack_permission_riders': 'conditional_attack_permission_riders_recipes',
    'attachment_attack_and_block_requirements': 'attachment_attack_and_block_requirements_recipes',
    'activated_target_library_inspection': 'activated_target_library_inspection_recipes',
    'activated_spell_copy_providers': 'activated_spell_copy_providers_recipes',
    'targeted_removal_damage_riders': 'targeted_removal_damage_riders_recipes',
    'ripple_library_spell_casting': 'ripple_library_spell_casting_recipes',
    'activated_landwalk_rider_composition': 'activated_landwalk_rider_composition_recipes',
    'attachment_phase_resource_receipts': 'attachment_phase_resource_receipts_recipes',
    'activated_library_hand_selection': 'activated_library_hand_selection_recipes',
    'hideaway_land_play_permissions': 'hideaway_land_play_permissions_recipes',
    'targeted_creature_exile_resource_spells': 'targeted_creature_exile_resource_spells_recipes',
    'surge_spell_history_payments': 'surge_spell_history_payments_recipes',
    'unleash_combat_rider_composition': 'unleash_combat_rider_composition_recipes',
    'aura_damage_protection_and_replacement': 'aura_damage_protection_and_replacement_recipes',
    'activated_library_battlefield_entry_riders': 'activated_library_battlefield_entry_riders_recipes',
    'hand_to_library_transition_spells': 'hand_to_library_transition_spells_recipes',
    'conditional_creature_destruction_spells': 'conditional_creature_destruction_spells_recipes',
    'qualified_spell_cost_reducer_riders': 'qualified_spell_cost_reducer_riders_recipes',
    'persist_undying_rider_composition': 'persist_undying_rider_composition_recipes',
    'aura_activated_recipient_changes': 'aura_activated_recipient_changes_recipes',
    'named_and_typed_library_reveal_effects': 'named_and_typed_library_reveal_effects_recipes',
    'artifact_enchantment_removal_riders': 'artifact_enchantment_removal_riders_recipes',
    'targeted_temporary_negative_stats': 'targeted_temporary_negative_stats_recipes',
    'activated_ability_fee_modifier_riders': 'activated_ability_fee_modifier_riders_recipes',
    'team_evasion_scope_composition': 'team_evasion_scope_composition_recipes',
    'aura_damage_keyword_and_trigger_receipts': 'aura_damage_keyword_and_trigger_receipts_recipes',
    'graveyard_library_restoration_effects': 'graveyard_library_restoration_effects_recipes',
    'mass_removal_search_riders': 'mass_removal_search_riders_recipes',
    'fixed_multi_recipient_damage_spells': 'fixed_multi_recipient_damage_spells_recipes',
    'advanced_cycling_compositions': 'advanced_cycling_compositions_recipes',
    'conditional_flying_stat_composition': 'conditional_flying_stat_composition_recipes',
    'aura_token_and_delayed_lifecycle_receipts': 'aura_token_and_delayed_lifecycle_receipts_recipes',
    'graveyard_library_position_riders': 'graveyard_library_position_riders_recipes',
    'named_planeswalker_companion_search_spells': 'named_planeswalker_companion_search_spells_recipes',
    'equal_multi_target_damage_spells': 'equal_multi_target_damage_spells_recipes',
    'miracle_first_draw_spell_payments': 'miracle_first_draw_spell_payments_recipes',
    'team_keyword_exclusion_archetypes': 'team_keyword_exclusion_archetypes_recipes',
    'aura_host_event_resource_receipts': 'aura_host_event_resource_receipts_recipes',
    'surveil_selection_and_permission_riders': 'surveil_selection_and_permission_riders_recipes',
    'graveyard_count_creature_stat_spells': 'graveyard_count_creature_stat_spells_recipes',
    'single_target_fixed_damage_riders': 'single_target_fixed_damage_riders_recipes',
    'graft_counter_transfer_rider_composition': 'graft_counter_transfer_rider_composition_recipes',
    'aura_controller_role_rules': 'aura_controller_role_rules_recipes',
    'battlefield_name_library_entry_spells': 'battlefield_name_library_entry_spells_recipes',
    'graveyard_library_replacement_riders': 'graveyard_library_replacement_riders_recipes',
    'receiver_damage_prevention_riders': 'receiver_damage_prevention_riders_recipes',
    'global_x_damage_scope': 'global_x_damage_scope_recipes',
    'ordinary_x_damage_spell_payments': 'ordinary_x_damage_spell_payments_recipes',
    'channel_harm_targeting': 'channel_harm_targeting_recipes',
    'life_gain_event_receipts': 'life_gain_event_receipts_recipes',
    'life_gain_amount_and_team_receipts': 'life_gain_amount_and_team_receipts_recipes',
    'life_gain_optional_payments': 'life_gain_optional_payments_recipes',
    'finite_counter_resource_activations': 'finite_counter_resource_activations_recipes',
    'negative_counter_entry_activations': 'negative_counter_entry_activations_recipes',
    'finite_land_resource_transitions': 'finite_land_resource_transitions_recipes',
    'targeted_tap_activation_timing': 'targeted_tap_activation_timing_recipes',
    'tap_activation_composed_effects': 'tap_activation_composed_effects_recipes',
    'sacrifice_exile_resource_costs': 'sacrifice_exile_resource_costs_recipes',
    'conditional_mana_production': 'conditional_mana_production_recipes',
    'permanent_threshold_resources': 'permanent_threshold_resources_recipes',
    'land_creature_counters': 'land_creature_counters_recipes',
    'resource_defined_creature_size': 'resource_defined_creature_size_recipes',
    'graveyard_creature_size_rules': 'graveyard_creature_size_rules_recipes',
    'conditional_creature_bonuses': 'conditional_creature_bonuses_recipes',
    'multicolor_blade_conditions': 'multicolor_blade_conditions_recipes',
    'permanent_condition_stat_rules': 'permanent_condition_stat_rules_recipes',
    'threshold_kind_creature_conditions': 'threshold_kind_creature_conditions_recipes',
    'conditional_lifelink_attack_riders': 'conditional_lifelink_attack_riders_recipes',
    'conditional_team_and_lone_modifiers': 'conditional_team_and_lone_modifiers_recipes',
    'life_threshold_creature_rules': 'life_threshold_creature_rules_recipes',
    'low_life_conditional_creatures': 'low_life_conditional_creatures_recipes',
    'life_total_cda_and_locks': 'life_total_cda_and_locks_recipes',
    'permanent_and_grave_count_cda': 'permanent_and_grave_count_cda_recipes',
    'count_sized_creature_keyword_rules': 'count_sized_creature_keyword_rules_recipes',
    'color_and_tribal_count_creature_rules': 'color_and_tribal_count_creature_rules_recipes',
    'composite_count_creature_rules': 'composite_count_creature_rules_recipes',
    'related_count_creature_rules': 'related_count_creature_rules_recipes',
    'size_and_keyword_creature_rules': 'size_and_keyword_creature_rules_recipes',
    'scaled_count_and_attachment_creature_rules': 'scaled_count_and_attachment_creature_rules_recipes',
    'equipment_support_creature_rules': 'equipment_support_creature_rules_recipes',
    'artifact_zones_and_multicolor_creature_rules': 'artifact_zones_and_multicolor_creature_rules_recipes',
    'activated_power_toughness_switch_rules': 'activated_power_toughness_switch_rules_recipes',
    'hybrid_creature_payment_and_combat_rules': 'hybrid_creature_payment_and_combat_rules_recipes',
    'phyrexian_creature_payment_and_combat_rules': 'phyrexian_creature_payment_and_combat_rules_recipes',
    'static_spell_casting_cost_and_permission_rules': 'static_spell_casting_cost_and_permission_rules_recipes',
    'activated_mana_resource_cost_and_filter_rules': 'activated_mana_resource_cost_and_filter_rules_recipes',
    'sacrifice_resource_mana_permanent_rules': 'sacrifice_resource_mana_permanent_rules_recipes',
    'derived_and_limited_mana_creature_rules': 'derived_and_limited_mana_creature_rules_recipes',
    'granted_mana_ability_scope_rules': 'granted_mana_ability_scope_rules_recipes',
    'werewolf_combat_riders': 'werewolf_combat_riders_recipes',
    'werewolf_triggered_riders': 'werewolf_triggered_riders_recipes',
    'werewolf_face_ability_riders': 'werewolf_face_ability_riders_recipes',
    'morph_additional_cohort_riders': 'morph_additional_cohort_riders_recipes',
    'morph_special_condition_riders': 'morph_special_condition_riders_recipes',
    'mandatory_attack_additional_riders': 'mandatory_attack_additional_riders_recipes',
    'spore_upkeep_additional_riders': 'spore_upkeep_additional_riders_recipes',
    'spore_synergy_riders': 'spore_synergy_riders_recipes',
    'strive_removal_copy_rewards': 'strive_removal_copy_rewards_recipes',
    'mandatory_attack_lifecycle_riders': 'mandatory_attack_lifecycle_riders_recipes',
    'monarch_additional_riders': 'monarch_additional_riders_recipes',
}

def extension_module(family):
    from importlib import import_module
    return import_module(EXTENSION_MODULES[family])

VARIANTS = {
    "variable_sweep": ("mixed_x0_0", "payment_x3_0", "pending_snapshot_x5_0"),
    "etb_damage_creature": ("entry_0", "payment_0", "pending_snapshot_0", "blink_0"),
    "death_damage_creature": ("destroy_0", "payment_0", "death_snapshot_0", "combat_death_0"),
    "variable_damage": ("survivor_x0_0", "payment_x3_0", "snapshot_x5_0"),
    "variable_value": ("effect_x0_0", "payment_x3_0", "pending_snapshot_x5_0"),
    "static_stats": ("static_0", "payment_0", "pending_snapshot_0"),
    "removal_activation": ("effect_0", "payment_0", "pending_snapshot_0"),
    "mass_removal": ("mixed_0", "payment_0", "pending_snapshot_0"),
    "value_flow": ("effect_0", "payment_0", "pending_snapshot_0"),
    "hand_exchange": ("effect_0", "payment_0", "pending_snapshot_0"),
    "target_removal": ("effect_0", "payment_0", "pending_snapshot_0"),
    "library_search": ("search_0", "payment_0", "pending_snapshot_0"),
    "landcycling": ("search_0", "payment_0", "pending_snapshot_0"),
    "land_search": ("search_0", "payment_0", "pending_snapshot_0"),
    "land_entry_mana": ("entry_0", "production_0_0", "pending_snapshot_0"),
    "entry_stats_creature": ("cast_0", "payment_0", "pending_snapshot_0", "blink_0"),
    "creature_conditions": ("entry_0", "cast_0", "combat_0", "untap_attack_0"),
    "mana_modes": ("entry_0", "zero_pool_fallback_0", "production_0_0_0_0"),
    "conditional_keyword": ("effect_0_0", "effect_3_0", "increase_0", "decrease_0"),
    "conditional_stats": ("effect_0_0", "effect_1_0", "snapshot_1_0", "increase_0"),
    "conditional_mana_land": ("entry_none_0", "production_none_0_0", "entry_snapshot_none_0", "mana_snapshot_0_0"),
    "mana_consequence": ("production_0_0", "payment_0_0", "prevention_0_0", "mana_snapshot_0_0"),
    "damage_activation": ("effect_0", "payment_0", "pending_snapshot_0", "prevention_0"),
    "tap_activation": ("effect_0", "payment_0", "pending_snapshot_0", "combat_block_0"),
    "token_creation": ("create_0", "payment_0", "pending_snapshot_0", "destroy_token_0"),
    "self_keyword_activation": ("effect_0", "payment_0", "pending_snapshot_0", "expired_probe_0"),
    "target_keyword_activation": ("effect_0", "payment_0", "pending_snapshot_0", "cleanup_0"),
    "target_stats_activation": ("effect_0", "payment_0", "pending_snapshot_0", "cleanup_0"),
    "passive_keyword_creature": ("cast_0", "payment_0", "snapshot_0", "unblocked_0"),
    "death_value_creature": ("destroy_0", "payment_0", "death_snapshot_0", "combat_death_0"),
    "etb_recovery_creature": ("entry_0", "payment_0", "pending_snapshot_0", "blink_0"),
    "etb_removal_creature": ("entry_0", "payment_0", "pending_snapshot_0", "blink_0"),
    "counter_damage_creature": ("unblocked_0", "blocked_0", "cleanup_0", "combat_snapshot_0"),
    "trigger_pump_creature": ("effect_0", "payment_0", "pending_snapshot_0", "cleanup_0"),
    "attack_pump_creature": ("attack_0", "payment_0", "declaration_snapshot_0", "cleanup_0"),
    "mass_stats": ("effect_0", "payment_0", "pending_snapshot_0", "cleanup_0"),
    "fixed_mill": ("effect_0", "payment_0", "pending_snapshot_0", "two_copies_0"),
    "value_activation": ("value_0", "payment_0", "pending_snapshot_0", "two_sources_0"),
    "equipment": ("attach_0", "equip_payment_0", "move_0", "pending_snapshot_0"),
    "permanent_mana": ("entry_0", "production_0_0", "payment_0_0", "ready_snapshot_0_0"),
    "cycling": ("cycle_0", "payment_0", "pending_snapshot_0", "two_copies_0"),
    "entry_counter_creature": ("cast_0", "payment", "snapshot_0", "blink_snapshot_0"),
    "lord_creature": ("cast_0", "payment", "snapshot_0", "combat_snapshot_0"),
    "etb_value_creature": ("cast", "payment", "snapshot", "bounce_recast"),
    "blocking_creature": ("cast", "payment", "snapshot", "combat_snapshot"),
    "combat_keyword_creature": ("cast", "payment", "snapshot", "combat_snapshot_0"),
    "tap_damage_creature": ("cast", "activation_payment", "pending_snapshot", "survivor"),
    "regenerate_creature": ("cast", "payment", "snapshot", "destroy"),
    "mana_creature": ("cast", "payment", "snapshot", "fresh_activation"),
    "defensive_creature": ("cast", "payment", "snapshot", "defense_snapshot"),
    "evasion_creature": ("cast", "payment", "snapshot", "combat_snapshot"),
    "self_pump_creature": ("activation", "activation_payment", "stacked_activations", "activation_snapshot"),
    "aura_control": ("friendly_cleanup", "payment", "insufficient_mana", "lost_target", "snapshot"),
    "aura_creature": ("friendly_cleanup", "payment", "insufficient_mana", "lost_target", "snapshot"),
    "grant_creature": ("friendly_cleanup", "payment", "insufficient_mana", "lost_target", "snapshot"),
    "sweep": ("mixed", "payment", "insufficient_mana", "snapshot"),
    "damage_spell": ("payment", "insufficient_mana", "snapshot"),
    "recover_card": ("return", "payment", "insufficient_mana", "empty", "lost_target", "snapshot"),
    "counter_spell": ("opponent", "own_spell", "payment", "insufficient_mana", "no_stack", "snapshot"),
    "creature_keywords": ("cast", "payment", "insufficient_mana", "snapshot", "fresh_attack", "unblocked",
                          "block_ground", "block_flying", "tapped_attacker", "tapped_blocker"),
    "reduce_creature": ("friendly_cleanup", "opponent_cleanup", "negative_power", "lethal", "lost_target", "empty", "wrong_target", "payment", "insufficient_mana", "snapshot"),
    "move_permanent": ("opponent", "friendly", "untapped", "lost_target", "empty", "wrong_target", "payment", "insufficient_mana", "snapshot"),
    "destroy_permanent": ("opponent", "friendly", "lost_target", "empty", "wrong_target", "payment", "insufficient_mana", "snapshot"),
    "draw_cards": ("ordered", "payment", "insufficient_mana", "snapshot"),
    "gain_life": ("gain", "injured", "payment", "insufficient_mana", "snapshot"),
    "pump_creature": ("friendly_cleanup", "opponent", "no_creature", "payment", "insufficient_mana", "snapshot"),
    "damage_any_target": ("survivor", "lethal", "opponent", "self", "lost_target", "payment", "insufficient_mana", "snapshot"),
}
VARIANTS.update({family: () for family in EXTENSION_MODULES})


def validate_context(oracle, registry, fixtures):
    """Fail closed if a pinned witness or shared board no longer fits a recipe."""
    for name, category in {"Sol Ring":"Artifact", "Gilded Lotus":"Artifact", "Glorious Anthem":"Enchantment",
                           "Honor of the Pure":"Enchantment", "Forest":"Land", "Plains":"Land"}.items():
        if name not in registry or category not in oracle.get(name,{}).get("type_line",""):
            raise ValueError(f"destruction witness no longer has reviewed Oracle type: {name}")
    for name, pt in {"Grizzly Bears": ("2", "2"), "Hill Giant": ("3", "3"),
                     "Shivan Dragon": ("5", "5"), "Llanowar Elves": ("1", "1"),
                     "Scaled Wurm": ("7", "6"), "Wall of Stone": ("0", "8"),
                     "Drudge Skeletons": ("1", "1"), "Erhnam Djinn": ("4", "5"),
                     "Suntail Hawk": ("1", "1"), "Giant Spider": ("2", "4"),
                     "Ornithopter": ("0", "2")}.items():
        record = oracle.get(name, {})
        if name not in registry or (record.get("power"), record.get("toughness")) != pt:
            raise ValueError(f"recipe witness no longer has reviewed Oracle characteristics: {name}")
    for name, colors, keyword in (("Grizzly Bears", ["G"], ""),
                                  ("Hill Giant", ["R"], ""),
                                  ("Shivan Dragon", ["R"], "Flying"),
                                  ("Wall of Stone", ["R"], "Defender"),
                                  ("Drudge Skeletons", ["B"], ""),
                                  ("Erhnam Djinn", ["G"], "")):
        record = oracle.get(name, {})
        if "Creature" not in record.get("type_line", "") or record.get("colors") != colors or keyword not in record.get("oracle_text", ""):
            raise ValueError(f"destruction predicate witness changed: {name}")
    for name, keyword in (("Suntail Hawk", "Flying"), ("Giant Spider", "Reach"), ("Ornithopter", "Flying")):
        if oracle[name].get("keywords") != [keyword] or "Creature" not in oracle[name].get("type_line", ""):
            raise ValueError(f"creature combat witness changed: {name}")
    if oracle.get("Lightning Bolt", {}).get("oracle_text") != "Lightning Bolt deals 3 damage to any target.":
        raise ValueError("recipe injury witness no longer matches reviewed Oracle")
    for name in ("empty_main", "stocked_zones"):
        f = fixtures[name]
        if f.get("life") != [20, 20] or f.get("mana") != [[10] * 6] * 2 or f.get("turn") != 0 or f.get("combat", False):
            raise ValueError(f"recipe fixture assumptions changed: {name}")
        if name == "empty_main" and f["cards"]:
            raise ValueError("recipe empty_main must be empty")
        if name == "stocked_zones":
            zones = {"hand": ["Grizzly Bears", "Giant Growth", "Lightning Bolt", "Plains"],
                     "library": ["Forest", "Plains", "Grizzly Bears", "Forest", "Mountain", "Island", "Lightning Bolt"],
                     "graveyard": ["Grizzly Bears", "Giant Growth", "Forest", "Sol Ring"],
                     "exile": ["Island", "Llanowar Elves"]}
            for player in (0, 1):
                for zone, expected in zones.items():
                    if [c["name"] for c in f["cards"] if c["player"] == player and c["zone"] == zone] != expected:
                        raise ValueError(f"recipe stocked_zones assumptions changed: player {player} {zone}")
            if any(c["zone"] == "battlefield" for c in f["cards"]):
                raise ValueError("recipe stocked_zones must not have battlefield permanents")


def cost_from_oracle(record):
    cost = record.get("mana_cost", "")
    symbols = re.findall(r"\{(\d+|[BUGRW])\}", cost)
    if not symbols or "".join("{" + s + "}" for s in symbols) != cost:
        raise ValueError("mana cost requires an unreviewed payment recipe")
    pools = [0] * 6
    for symbol in symbols:
        pools[0 if symbol.isdigit() else COLORS[symbol]] += int(symbol) if symbol.isdigit() else 1
    if not 1 <= sum(pools) <= 10:
        raise ValueError("mana cost exceeds reviewed fixture range")
    return pools


def classify(name, oracle):
    """Return supported parameters or a precise reason for manual authoring."""
    if not oracle:
        return None, "missing Oracle mapping"
    if oracle.get("selected_face") or oracle.get("card_faces") or oracle.get("layout", "normal") != "normal":
        return None, "multi-face or alternate-layout record"
    if oracle.get("type_line") not in ("Instant", "Sorcery") or oracle.get("keywords"):
        return None, "type or keywords outside reviewed spell families"
    try:
        mana = cost_from_oracle(oracle)
    except ValueError as error:
        return None, str(error)
    text = oracle.get("oracle_text", "")
    match = re.fullmatch(r"Draw (a|two|three|four) cards?\.", text)
    if match:
        # Keep singular/plural grammar strict rather than normalizing text.
        n = WORDS[match[1]]
        if text != f"Draw {match[1]} {'card' if n == 1 else 'cards'}.":
            return None, "unreviewed draw wording"
        return dict(family="draw_cards", amount=n, mana=mana), None
    match = re.fullmatch(r"You gain (\d+) life\.", text)
    if match and 1 <= int(match[1]) <= 20:
        return dict(family="gain_life", amount=int(match[1]), mana=mana), None
    match = re.fullmatch(r"Target creature gets \+(\d+)/\+(\d+) until end of turn\.", text)
    if match and all(0 <= int(x) <= 10 for x in match.groups()) and sum(map(int, match.groups())) > 0:
        return dict(family="pump_creature", power=int(match[1]), toughness=int(match[2]), mana=mana), None
    # Escape the *Oracle* name, including punctuation. No substring matching.
    match = re.fullmatch(re.escape(oracle.get("name", name)) + r" deals (\d+) damage to any target\.", text)
    if match and 1 <= int(match[1]) <= 4:
        return dict(family="damage_any_target", amount=int(match[1]), mana=mana), None
    return None, "Oracle text or amount outside reviewed wording patterns"


def step(op, **values):
    return dict(op=op, **values)


def card(name, ref, player=0, zone="battlefield"):
    return dict(name=name, ref=ref, player=player, zone=zone)


def observe(ref, property, value):
    return step("assert_card", ref=ref, property=property, value=value)


def cast(ref="source", target=None, recipient=None):
    """Queue choices before the real cast, then drain the real stack."""
    choices = ([step("choose_target", ref=target, player=0)] if target else
               [step("choose_player", player=0, value=recipient)] if recipient is not None else [])
    return choices + [step("cast", ref=ref, value=1), step("resolve"), step("assert_choices_consumed")]


def exact_mana(pools):
    return [step("set_mana", player=0, color=i, value=n) for i, n in enumerate(pools)]


def explicit_spec(declaration, oracle):
    """Validate author-reviewed parameters without parsing Oracle prose.

    The full text pin forces re-review on Oracle refresh; it is not proof that
    the author's parameters or selected scenarios accurately describe the card.
    """
    from hybrid_creature_recipes import applies, specification
    if applies(declaration):return specification(declaration,oracle)
    if declaration.get('family') in EXTENSION_MODULES:
        return extension_module(declaration['family']).spec(declaration,oracle)
    if declaration.get('family')=='variable_sweep':
        from variable_sweep_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='etb_damage_creature':
        from etb_damage_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='death_damage_creature':
        from death_damage_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='variable_damage':
        from variable_damage_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='variable_value':
        from variable_value_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='static_stats':
        from static_stats_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='removal_activation':
        from removal_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='mass_removal':
        from mass_removal_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='value_flow':
        from value_flow_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='hand_exchange':
        from hand_exchange_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='target_removal':
        from removal_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='library_search':
        from library_search_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='landcycling':
        from landcycling_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='land_search':
        from land_search_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='land_entry_mana':
        from land_entry_mana_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='entry_stats_creature':
        from entry_stats_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='creature_conditions':
        from creature_conditions_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='mana_modes':
        from mana_modes_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='conditional_keyword':
        from conditional_keyword_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='conditional_stats':
        from conditional_stats_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='conditional_mana_land':
        from conditional_mana_land_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='mana_consequence':
        from mana_consequence_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='damage_activation':
        from damage_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='tap_activation':
        from tap_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='token_creation':
        from token_creation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='self_keyword_activation':
        from self_keyword_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='target_keyword_activation':
        from target_keyword_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='target_stats_activation':
        from target_stats_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='passive_keyword_creature':
        from passive_keyword_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='death_value_creature':
        from death_value_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='etb_recovery_creature':
        from etb_recovery_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='etb_removal_creature':
        from etb_removal_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='counter_damage_creature':
        from counter_damage_creature_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='trigger_pump_creature':
        from trigger_pump_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='attack_pump_creature':
        from attack_pump_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='mass_stats':
        from mass_stats_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='fixed_mill':
        from mill_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='value_activation':
        from value_activation_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='equipment':
        from equipment_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='permanent_mana':
        from permanent_mana_recipes import spec
        return spec(declaration,oracle)
    if declaration.get('family')=='cycling':
        from cycling_recipes import spec
        return spec(declaration,oracle)
    family = declaration.get("family")
    if family not in VARIANTS:
        raise ValueError("unknown explicit recipe family")
    if family in ("aura_creature", "aura_control"):
        allowed_types=("Enchantment — Aura", "Snow Enchantment — Aura")
        if family == "aura_control":allowed_types += ("Kindred Enchantment — Rebel Aura",)
        if (not oracle or oracle.get("type_line") not in allowed_types
                or oracle.get("layout", "normal") != "normal" or oracle.get("selected_face") or oracle.get("card_faces")
                or family == "aura_creature" and not oracle.get("oracle_text", "").startswith(("Enchant creature\n", "Enchant creature ("))):
            raise ValueError("Aura recipe requires a normal single-face creature Aura")
        if declaration.get("oracle_text") != oracle.get("oracle_text") or "variants" not in declaration:
            raise ValueError("Aura recipe requires pinned Oracle text and reviewed variants")
        from grant_recipes import spec
        if family == "aura_control":
            scopes={"creature":"Enchant creature", "permanent":"Enchant permanent", "nonland":"Enchant nonland permanent", "artifact_or_creature":"Enchant artifact or creature"}
            parameters=declaration.get("params")
            scope=parameters.get("scope") if isinstance(parameters,dict) else None
            if not isinstance(scope,str) or scope not in scopes or not any(line==scopes[scope] or line.startswith(scopes[scope]+" (") for line in oracle["oracle_text"].splitlines()):
                raise ValueError("Aura control scope requires the reviewed Oracle enchant line")
        return spec(declaration.get("params"), cost_from_oracle(oracle), family)
    if family in ("creature_keywords", "self_pump_creature", "evasion_creature", "defensive_creature", "mana_creature", "regenerate_creature", "etb_value_creature", "blocking_creature", "tap_damage_creature", "combat_keyword_creature", "lord_creature", "entry_counter_creature"):
        if family == "entry_counter_creature":
            from entry_counter_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "lord_creature":
            from lord_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "combat_keyword_creature":
            from combat_keyword_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "tap_damage_creature":
            from tap_damage_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "blocking_creature":
            from blocking_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "etb_value_creature":
            from etb_value_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "regenerate_creature":
            from regenerate_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "mana_creature":
            from mana_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "defensive_creature":
            from defensive_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "evasion_creature":
            from evasion_creature_recipes import spec
            return spec(declaration, oracle)
        if family == "self_pump_creature":
            from pump_creature_recipes import spec
            return spec(declaration, oracle)
        from creature_recipes import spec
        return spec(declaration, oracle)
    if family == "counter_spell":
        if not oracle or oracle.get("type_line") != "Instant" or oracle.get("layout", "normal") != "normal" or oracle.get("selected_face") or oracle.get("card_faces"):
            raise ValueError("counterspell recipe requires a normal single-face Instant")
        if not isinstance(declaration.get("oracle_text"), str) or not declaration["oracle_text"] or declaration["oracle_text"] != oracle.get("oracle_text"):
            raise ValueError("counterspell Oracle text changed or is missing; review the declaration")
        if "variants" not in declaration:
            raise ValueError("counterspell recipe requires reviewed variants")
        from counter_recipes import spec
        return spec(declaration.get("params"), cost_from_oracle(oracle))
    if (not oracle or oracle.get("selected_face") or oracle.get("card_faces")
            or oracle.get("layout", "normal") != "normal"
            or oracle.get("type_line") not in ("Instant", "Sorcery")
               and not (family in ("sweep", "grant_creature") and oracle.get("type_line") in ("Instant — Arcane", "Sorcery — Arcane"))):
        raise ValueError("explicit recipe requires a normal single-face Instant or Sorcery")
    text = declaration.get("oracle_text")
    if not isinstance(text, str) or not text or text != oracle.get("oracle_text"):
        raise ValueError("explicit recipe Oracle text changed or is missing; review the declaration")
    parameters = declaration.get("params")
    if family == "grant_creature":
        if "variants" not in declaration:
            raise ValueError("ability-grant recipes require reviewed variants")
        from grant_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    if family == "sweep":
        if "variants" not in declaration:
            raise ValueError("sweep recipes require reviewed variants")
        from sweep_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    if family == "damage_spell":
        if "variants" not in declaration:
            raise ValueError("damage recipes require reviewed variants")
        from damage_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    if family == "recover_card":
        if "variants" not in declaration:
            raise ValueError("recovery recipes require reviewed variants")
        from graveyard_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    if family == "reduce_creature":
        from stat_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    if family == "move_permanent":
        from movement_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    if family == "destroy_permanent":
        from destruction_recipes import spec
        return spec(parameters, cost_from_oracle(oracle))
    limits = ({"power": (0, 10), "toughness": (0, 10)} if family == "pump_creature" else
              {"amount": (1, {"draw_cards": 4, "gain_life": 20, "damage_any_target": 4}[family])})
    required = set(limits)
    optional = ({"draw": (1, 4)} if family == "gain_life" else
                {"draw": (1, 4), "gain_life": (1, 20), "self_damage": (1, 4), "lose_life": (1, 10)}
                if family in ("pump_creature", "damage_any_target") else {})
    limits.update(optional)
    if (not isinstance(parameters, dict) or not required <= set(parameters) or set(parameters) - set(limits)
            or any(type(parameters[key]) is not int or not low <= parameters[key] <= high
                   for key, (low, high) in limits.items() if key in parameters)
            or family == "pump_creature" and parameters["power"] + parameters["toughness"] == 0):
        raise ValueError("explicit recipe parameters are missing, unknown, or outside reviewed ranges")
    if "variants" not in declaration:
        raise ValueError("explicit recipe requires reviewed variants for this card's additional effects")
    return dict(family=family, mana=cost_from_oracle(oracle), **parameters)


def expand(card_name, csvid, declaration, oracle, registry, oracle_context=None):
    from hybrid_creature_recipes import applies, expand as hybrid
    if applies(declaration):return hybrid(card_name,csvid,declaration,oracle,registry,oracle_context)
    return _expand_plain(card_name,csvid,declaration,oracle,registry,oracle_context)


def _expand_plain(card_name, csvid, declaration, oracle, registry, oracle_context=None):
    if not isinstance(declaration, dict):
        raise ValueError("recipe declaration must be an object")
    version = declaration.get("version")
    if type(version) is not int or version not in (VERSION, 2):
        raise ValueError("recipe requires explicit supported version")
    allowed = {"family", "version", "variants"} | ({"params", "oracle_text", "resolve_dialogs", "resolve_zones", "cast_dialogs", "repeat_cast_dialogs", "setup", "eligibility_only", "cast_target_first", "cast_target_count"} if version == 2 else set())
    if version == 2 and declaration.get('family') in ('etb_removal_creature','etb_recovery_creature','library_search'):allowed |= {'trigger_priority'}
    if version == 2 and declaration.get('family') == 'self_pump_creature':allowed |= {'activation_dialog','activation_dialogs','activation_cancel_mana'}
    if version == 2 and declaration.get('family') in ('value_activation','hand_exchange','value_flow'):allowed |= {'activation_dialogs'}
    if version == 2 and declaration.get('family') in ('hand_exchange','value_flow'):allowed |= {'target_choices'}
    if version == 2 and declaration.get('family') in ('mass_removal','edict_spell','discard_spell_extension'):allowed |= {'target_choices'}
    if version == 2 and declaration.get('family') == 'removal_activation':allowed |= {'activation_dialogs'}
    if version == 2 and declaration.get('family') == 'land_search':allowed |= {'activation_dialogs'}
    if version == 2 and declaration.get('family') == 'library_search':allowed |= {'activation_dialogs','denied_activation_dialogs','entry_dialogs','decline_entry_dialogs','trigger_players','gate_menu'}
    if set(declaration) - allowed:
        raise ValueError("unknown recipe declaration fields")
    dialogs = declaration.get("resolve_dialogs", [])
    if (not isinstance(dialogs, list) or any(type(n) is not int or not 0 <= n <= 32 for n in dialogs)):
        raise ValueError("resolve_dialogs must contain reviewed zero-based dialog choices")
    support = declaration.get("setup", [])
    if (not isinstance(support,list) or any(not isinstance(c,dict) or set(c)-{"name","ref","player","zone","state"}
            or not {"name","ref","player","zone"} <= set(c)
            or c["name"] not in registry or not isinstance(c["ref"],str) or not c["ref"].startswith("support_")
            or type(c["player"]) is not int or c["player"] not in (0,1) or c["zone"]!="battlefield"
            or c.get("state",[]) not in ([],["tapped"]) for c in support)
            or len({c["ref"] for c in support}) != len(support)):
        raise ValueError("recipe setup requires unique support_ refs for reviewed battlefield cards")
    if version == 2:
        spec = explicit_spec(declaration, oracle)
    else:
        spec, reason = classify(card_name, oracle)
        if not spec or declaration.get("family") != spec["family"]:
            raise ValueError(f"recipe does not match pinned Oracle: {reason or 'family mismatch'}")
    family = spec["family"]
    variants = declaration.get("variants", list(VARIANTS[family]))
    supported_variants = set(VARIANTS[family]) | ({"lost_target"} if version == 2 and family == "pump_creature" else set())
    if family in EXTENSION_MODULES:
        module = extension_module(family)
        if family == 'token_trigger_creation':
            module.validate_witnesses(oracle_context,registry,spec)
        else:
            module.validate_witnesses(oracle_context,registry)
        supported_variants = set(module.variants(spec))
    if family == 'variable_sweep':
        from variable_sweep_recipes import variants as sweep_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(sweep_variants(spec))
    if family == 'etb_damage_creature':
        from etb_damage_creature_recipes import variants as entry_damage_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(entry_damage_variants(spec))
    if family == 'death_damage_creature':
        from death_damage_recipes import variants as death_damage_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(death_damage_variants(spec))
    if family == 'variable_damage':
        from variable_damage_recipes import variants as damage_variants,validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(damage_variants(spec))
    if family == 'variable_value':
        from variable_value_recipes import variants as value_variants,validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(value_variants(spec))
    if family == 'static_stats':
        from static_stats_recipes import variants as static_variants,validate_witnesses
        validate_witnesses(oracle_context,registry,spec)
        supported_variants=set(static_variants(spec))
    if family == 'removal_activation':
        from removal_activation_recipes import variants as removal_activation_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(removal_activation_variants(spec))
    if family == 'mass_removal':
        from mass_removal_recipes import variants as mass_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(mass_variants(spec))
    if family in ('hand_exchange','value_flow'):
        from hand_exchange_recipes import variants as exchange_variants, validate_witnesses
        if family == 'value_flow':
            from value_flow_recipes import variants as exchange_variants
        validate_witnesses(oracle_context,registry)
        supported_variants = set(exchange_variants(spec))
    if family == 'target_removal':
        from removal_recipes import variants as removal_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants = set(removal_variants(spec))
    if family == 'library_search':
        from library_search_recipes import variants as library_variants, validate_witnesses
        validate_witnesses(oracle_context,registry,spec)
        supported_variants = set(library_variants(spec))
    if family == 'landcycling':
        from landcycling_recipes import variants as landcycling_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants = set(landcycling_variants(spec))
    if family == 'land_search':
        from land_search_recipes import variants as search_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants = set(search_variants(spec))
    if family == 'land_entry_mana':
        from land_entry_mana_recipes import variants as land_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants = set(land_variants(spec))
    if family == 'entry_stats_creature':
        from entry_stats_creature_recipes import variants as entry_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants = set(entry_variants(spec))
    if family in ("grant_creature", "aura_creature", "aura_control"):
        from grant_recipes import variants as grant_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        if family in ("aura_creature", "aura_control"):
            for witness, cost, text in (("Disenchant", "{1}{W}", "Destroy target artifact or enchantment."),
                    ("Disperse", "{1}{U}", "Return target nonland permanent to its owner's hand.")):
                r=oracle_context.get(witness, {})
                if witness not in registry or (r.get("mana_cost"),r.get("oracle_text")) != (cost,text):
                    raise ValueError(f"Aura action witness changed: {witness}")
        if family == "aura_control":
            for witness, power, toughness, text in (("Furnace Whelp","2","2","Flying\n{R}: This creature gets +1/+0 until end of turn."),
                    ("Llanowar Elves","1","1","{T}: Add {G}."), ("Wirewood Elf","1","2","{T}: Add {G}.")):
                r=oracle_context.get(witness,{})
                if witness not in registry or "Creature" not in r.get("type_line","") or (r.get("power"),r.get("toughness"),r.get("oracle_text")) != (power,toughness,text):
                    raise ValueError(f"Aura activation witness changed: {witness}")
        supported_variants = set(grant_variants(spec))
    if family == "creature_conditions":
        from creature_conditions_recipes import variants as creature_condition_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(creature_condition_variants(spec))
    if family == "mana_modes":
        from mana_modes_recipes import variants as mana_modes_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(mana_modes_variants(spec))
    if family == "conditional_keyword":
        from conditional_keyword_recipes import variants as conditional_keyword_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(conditional_keyword_variants(spec))
    if family == "conditional_stats":
        from conditional_stats_recipes import variants as conditional_stat_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(conditional_stat_variants(spec))
    if family == "conditional_mana_land":
        from conditional_mana_land_recipes import variants as conditional_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(conditional_variants(spec))
    if family == "mana_consequence":
        from mana_consequence_recipes import variants as consequence_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(consequence_variants(spec))
    if family == "damage_activation":
        from damage_activation_recipes import variants as damage_activation_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(damage_activation_variants(spec))
    if family == "tap_activation":
        from tap_activation_recipes import variants as tap_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(tap_variants(spec))
    if family == "token_creation":
        from token_creation_recipes import variants as token_variants, validate_witnesses
        validate_witnesses(oracle_context,registry,spec)
        supported_variants=set(token_variants(spec))
    if family == "self_keyword_activation":
        from self_keyword_activation_recipes import variants as self_keyword_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(self_keyword_variants(spec))
    if family == "target_keyword_activation":
        from target_keyword_activation_recipes import variants as keyword_activation_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(keyword_activation_variants(spec))
    if family == "target_stats_activation":
        from target_stats_activation_recipes import variants as target_stats_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(target_stats_variants(spec))
    if family == "passive_keyword_creature":
        from passive_keyword_creature_recipes import variants as passive_variants
        supported_variants=set(passive_variants(spec))
    if family == "creature_keywords":
        from creature_recipes import variants as creature_variants
        supported_variants = set(creature_variants(spec))
    if family == "death_value_creature":
        from death_value_creature_recipes import variants as death_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(death_variants(spec))
    if family == "etb_removal_creature":
        from etb_removal_creature_recipes import variants as etb_removal_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(etb_removal_variants(spec))
    if family == "etb_recovery_creature":
        from etb_recovery_creature_recipes import variants as recovery_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(recovery_variants(spec))
    if family == "counter_damage_creature":
        from counter_damage_creature_recipes import variants as counter_damage_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants=set(counter_damage_variants(spec))
    if family == "entry_counter_creature":
        from entry_counter_creature_recipes import variants as entry_counter_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(entry_counter_variants(spec))
    if family == "trigger_pump_creature":
        from trigger_pump_recipes import variants as trigger_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(trigger_variants(spec))
    if family == "attack_pump_creature":
        from attack_pump_recipes import variants as attack_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(attack_variants(spec))
    if family == "mass_stats":
        from mass_stats_recipes import variants as mass_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(mass_variants(spec))
    if family == "fixed_mill":
        from mill_recipes import variants as mill_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(mill_variants(spec))
    if family == "value_activation":
        from value_activation_recipes import variants as value_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(value_variants(spec))
    if family == "equipment":
        from equipment_recipes import variants as equipment_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(equipment_variants(spec))
    if family == "permanent_mana":
        from permanent_mana_recipes import variants as permanent_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(permanent_variants(spec))
    if family == "cycling":
        from cycling_recipes import variants as cycling_variants, validate_witnesses
        validate_witnesses(oracle_context,registry)
        supported_variants=set(cycling_variants(spec))
    if family == "lord_creature":
        from lord_creature_recipes import variants as lord_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(lord_variants(spec))
    if family == "combat_keyword_creature":
        from combat_keyword_creature_recipes import variants as combat_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(combat_variants(spec))
    if family == "tap_damage_creature":
        from tap_damage_creature_recipes import variants as tap_damage_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(tap_damage_variants(spec))
    if family == "blocking_creature":
        from blocking_creature_recipes import variants as blocking_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(blocking_variants(spec))
    if family == "etb_value_creature":
        from etb_value_creature_recipes import variants as entry_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(entry_variants(spec))
    if family == "regenerate_creature":
        from regenerate_creature_recipes import variants as regeneration_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(regeneration_variants(spec))
    if family == "mana_creature":
        from mana_creature_recipes import variants as mana_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(mana_variants(spec))
    if family == "defensive_creature":
        from defensive_creature_recipes import variants as defensive_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(defensive_variants(spec))
    if family == "evasion_creature":
        from evasion_creature_recipes import variants as evasion_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(evasion_variants(spec))
    if family == "self_pump_creature":
        from pump_creature_recipes import variants as pump_variants, validate_witnesses
        validate_witnesses(oracle_context, registry)
        supported_variants = set(pump_variants(spec))
    if family == "counter_spell":
        from counter_recipes import variants as counter_variants
        supported_variants = set(counter_variants(spec))
    if family == "recover_card":
        from graveyard_recipes import validate_witnesses, variants as recovery_variants
        validate_witnesses(oracle_context, registry)
        supported_variants = set(recovery_variants(spec, oracle_context))
    if family == "damage_spell":
        from damage_recipes import validate_witnesses, variants as damage_variants
        validate_witnesses(oracle_context, registry)
        supported_variants = set(damage_variants(spec, oracle_context))
    if family == "sweep":
        from sweep_recipes import validate_witnesses, variants as sweep_variants
        validate_witnesses(oracle_context, registry)
        supported_variants = set(sweep_variants(spec))
    if family == "destroy_permanent": supported_variants |= {"target_"+t for t in spec["targets"]}
    if family == "move_permanent": supported_variants |= {"target_"+t for t in spec["targets"]} | {"wrong_controller", "wrong_state"}
    if (not isinstance(variants, list) or not variants or any(v not in supported_variants for v in variants)
            or len(set(variants)) != len(variants)):
        raise ValueError("unknown, empty, or duplicate recipe variants")
    eligibility = declaration.get("eligibility_only", [])
    if (not isinstance(eligibility, list) or any(not isinstance(v, str) for v in eligibility)
            or len(set(eligibility)) != len(eligibility)
            or any(v not in variants or v not in ("opponent_cleanup", "opponent_unblocked", "expired_flying") for v in eligibility)
            or eligibility and (family != "grant_creature" or spec.get("controller", "any") != "any")):
        raise ValueError("eligibility_only requires reviewed opposing-target grant variants")
    if "cast_target_first" in declaration and (declaration["cast_target_first"] is not True or family != "grant_creature"):
        raise ValueError("cast_target_first requires a reviewed grant decision order")
    if "cast_target_count" in declaration and (family != "aura_creature"
            or type(declaration["cast_target_count"]) is not int or declaration["cast_target_count"] not in (1,2)):
        raise ValueError("cast_target_count requires a reviewed Aura presentation sequence")
    resolve_zones = declaration.get("resolve_zones", {})
    if (not isinstance(resolve_zones, dict)
            or any(v not in variants or v == "lost_target" or not isinstance(choices, list)
                   or not choices or len(choices) > 32
                   or any(type(n) is not int or not -1 <= n <= 499 for n in choices)
                   for v, choices in resolve_zones.items())):
        raise ValueError("resolve_zones requires reviewed resolution variants and zone choices")

    def with_zone_choices(cases):
        for case in cases:
            variant = case["_recipe"]["variant"]
            choices = resolve_zones.get(variant, [])
            if not choices:
                continue
            steps = []
            pending_source = False
            source_resolutions = 0
            for action in case["steps"]:
                if action["op"] == "cast":
                    pending_source = action.get("ref", "source") == "source"
                if action["op"] == "resolve":
                    if pending_source:
                        steps += [step("choose_zone", player=0, value=n) for n in choices]
                        source_resolutions += 1
                    pending_source = False
                steps.append(action)
            if not source_resolutions:
                raise ValueError("resolve_zones variant does not resolve a spell")
            case["steps"] = steps
            case["_recipe"]["resolve_zones"] = choices
        return cases
    cast_dialogs = declaration.get("cast_dialogs", {})
    if (not isinstance(cast_dialogs, dict)
            or any(v not in variants or not isinstance(choices, list)
                   or any(type(n) is not int or not 0 <= n <= 32 for n in choices) for v, choices in cast_dialogs.items())
            or cast_dialogs and family not in ("move_permanent", "sweep", "grant_creature")):
        raise ValueError("cast_dialogs requires reviewed movement/sweep/grant variants and zero-based choices")
    repeat_dialogs = declaration.get("repeat_cast_dialogs", {})
    if (not isinstance(repeat_dialogs, dict)
            or any(v != "stacking" or v not in variants or not isinstance(choices, list)
                   or any(type(n) is not int or not 0 <= n <= 32 for n in choices) for v, choices in repeat_dialogs.items())
            or repeat_dialogs and family != "sweep"):
        raise ValueError("repeat_cast_dialogs requires reviewed sweep stacking choices")

    def identity(name):
        if name not in registry:
            raise ValueError(f"recipe witness missing from registry: {name}")
        return registry[name]["csvid"]

    if family in EXTENSION_MODULES:
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('extension recipes require dedicated cases for custom setup/decisions')
        return extension_module(family).expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'variable_sweep':
        if dialogs or support or resolve_zones or cast_dialogs:raise ValueError('variable sweeps need dedicated cases for custom setup/decisions')
        from variable_sweep_recipes import expand as variable_sweep
        return variable_sweep(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'etb_damage_creature':
        if dialogs or support or resolve_zones or cast_dialogs:raise ValueError('entry damage needs dedicated cases for custom setup/decisions')
        from etb_damage_creature_recipes import expand as entry_damage
        return entry_damage(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'death_damage_creature':
        if dialogs or support or resolve_zones or cast_dialogs:raise ValueError('death damage needs dedicated cases for custom setup/decisions')
        from death_damage_recipes import expand as death_damage
        return death_damage(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'variable_damage':
        if dialogs or support or resolve_zones or cast_dialogs:raise ValueError('variable damage needs dedicated cases for custom setup/decisions')
        from variable_damage_recipes import expand as variable_damage
        return variable_damage(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'variable_value':
        if dialogs or support or resolve_zones or cast_dialogs:raise ValueError('variable values need dedicated cases for custom setup/decisions')
        from variable_value_recipes import expand as variable_values
        return variable_values(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'static_stats':
        if dialogs or support or resolve_zones or cast_dialogs:raise ValueError('static stats need dedicated cases for custom setup/decisions')
        from static_stats_recipes import expand as statics
        return statics(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'removal_activation':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('removal activation custom setup and decisions require dedicated cases')
        from removal_activation_recipes import expand as removal_activation_expand
        return removal_activation_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'mass_removal':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('mass removal custom setup and decisions require dedicated cases')
        from mass_removal_recipes import expand as mass_expand
        return mass_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family in ('hand_exchange','value_flow'):
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('hand exchange custom setup and decisions require dedicated cases')
        from hand_exchange_recipes import expand as exchange_expand
        return exchange_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'target_removal':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('removal custom setup and decisions require dedicated cases')
        from removal_recipes import expand as removal_expand
        return removal_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'library_search':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('library tutor custom setup and decisions require dedicated cases')
        from library_search_recipes import expand as library_expand
        return library_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'landcycling':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('landcycling custom setup and decisions require dedicated cases')
        from landcycling_recipes import expand as landcycling_expand
        return landcycling_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'land_search':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('search custom setup and resolution decisions require dedicated cases')
        from land_search_recipes import expand as search_expand
        return search_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'land_entry_mana':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('land entry custom decisions and support require dedicated cases')
        from land_entry_mana_recipes import expand as land_entry_expand
        return land_entry_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == 'entry_stats_creature':
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('entry stat custom decisions and support require dedicated cases')
        from entry_stats_creature_recipes import expand as entry_stats_expand
        return entry_stats_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "creature_conditions":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('creature-condition custom setup and decisions require dedicated cases')
        from creature_conditions_recipes import expand as creature_condition_expand
        return creature_condition_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "mana_modes":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('mana-mode custom setup and decisions require dedicated cases')
        from mana_modes_recipes import expand as mana_modes_expand
        return mana_modes_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "conditional_keyword":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('conditional-keyword custom setup and decisions require dedicated cases')
        from conditional_keyword_recipes import expand as conditional_keyword_expand
        return conditional_keyword_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "conditional_stats":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('conditional-stat custom setup and decisions require dedicated cases')
        from conditional_stats_recipes import expand as conditional_stat_expand
        return conditional_stat_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "conditional_mana_land":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('conditional land custom setup and decisions require dedicated cases')
        from conditional_mana_land_recipes import expand as conditional_land_expand
        return conditional_land_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "mana_consequence":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('mana consequence custom setup and decisions require dedicated cases')
        from mana_consequence_recipes import expand as mana_consequence_expand
        return mana_consequence_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "damage_activation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('damage activation custom setup and decisions require dedicated cases')
        from damage_activation_recipes import expand as activated_damage
        return activated_damage(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "tap_activation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('tap/untap custom setup and decisions require dedicated cases')
        from tap_activation_recipes import expand as tap_expand
        return tap_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "token_creation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('token creation custom setup and decisions require dedicated cases')
        from token_creation_recipes import expand as token_expand
        return token_expand(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "self_keyword_activation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("self keyword abilities require dedicated cases for custom decisions/setup")
        from self_keyword_activation_recipes import expand as self_keywords
        return self_keywords(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "target_keyword_activation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("keyword abilities require dedicated cases for custom decisions/setup")
        from target_keyword_activation_recipes import expand as keyword_activation
        return keyword_activation(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "target_stats_activation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("target stats abilities require dedicated cases for custom decisions/setup")
        from target_stats_activation_recipes import expand as targeted_stats
        return targeted_stats(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "passive_keyword_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("passive keyword components require dedicated cases for custom decisions/setup")
        from passive_keyword_creature_recipes import expand as passive_keywords
        return passive_keywords(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "death_value_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("death recipes require dedicated cases for custom decisions/setup")
        from death_value_creature_recipes import expand as death_receipt
        return death_receipt(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "etb_recovery_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("entry recovery recipes require dedicated cases for custom decisions/setup")
        from etb_recovery_creature_recipes import expand as entry_recovery
        return entry_recovery(card_name,csvid,declaration,spec,variants,registry,oracle_context)

    if family == "etb_removal_creature":
        if support or resolve_zones or cast_dialogs:
            raise ValueError("entry removal recipes require dedicated cases for custom setup/zone/cast decisions")
        from etb_removal_creature_recipes import expand as etb_removal
        return etb_removal(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "counter_damage_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("counter damage recipes require dedicated cases for custom decisions/setup")
        from counter_damage_creature_recipes import expand as counter_damage
        return counter_damage(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "entry_counter_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("entry counter recipes require dedicated cases for custom decisions/setup")
        from entry_counter_creature_recipes import expand as entry_counters
        return entry_counters(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "trigger_pump_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("trigger pump recipes require dedicated cases for custom decisions/setup")
        from trigger_pump_recipes import expand as trigger
        return trigger(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "attack_pump_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("attack pump recipes require dedicated cases for custom decisions/setup")
        from attack_pump_recipes import expand as attack
        return attack(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "mass_stats":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("mass stats recipes require dedicated cases for custom decisions/setup")
        from mass_stats_recipes import expand as mass
        return mass(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "fixed_mill":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("fixed mill recipes require dedicated cases for custom decisions/setup")
        from mill_recipes import expand as mill
        return mill(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "value_activation":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("value activation recipes require dedicated cases for custom decisions/setup")
        from value_activation_recipes import expand as value_activation
        return value_activation(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "equipment":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("equipment recipes require dedicated cases for custom decisions/setup")
        from equipment_recipes import expand as equipment
        return equipment(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "permanent_mana":
        if dialogs or support or declaration.get("resolve_zones") or declaration.get("cast_dialogs") or declaration.get("repeat_cast_dialogs"):
            raise ValueError("mana permanent recipes require dedicated cases for custom decisions/setup")
        from permanent_mana_recipes import expand as permanent_mana
        return permanent_mana(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "cycling":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError('cycling recipes require dedicated cases for custom decisions/setup')
        from cycling_recipes import expand as cycling
        return cycling(card_name,csvid,declaration,spec,variants,registry,oracle_context)
    if family == "lord_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("lord recipes require dedicated cases for custom decisions/setup")
        from lord_creature_recipes import expand as lords
        return lords(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "combat_keyword_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("combat keyword recipes require dedicated cases for custom decisions/setup")
        from combat_keyword_creature_recipes import expand as combat_creatures
        return combat_creatures(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "tap_damage_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("tap damage recipes require dedicated cases for custom decisions/setup")
        from tap_damage_creature_recipes import expand as shooters
        return shooters(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "blocking_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("blocking recipes require dedicated cases for custom decisions/setup")
        from blocking_creature_recipes import expand as blockers
        return blockers(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "etb_value_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("entry recipes require dedicated cases for custom decisions/setup")
        from etb_value_creature_recipes import expand as entry_creatures
        return entry_creatures(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "regenerate_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("regeneration recipes require dedicated cases for custom decisions/setup")
        from regenerate_creature_recipes import expand as regenerators
        return regenerators(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "mana_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("mana recipes require dedicated cases for custom decisions/setup")
        from mana_creature_recipes import expand as mana_creatures
        return mana_creatures(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "defensive_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("defensive recipes require dedicated cases for custom decisions/setup")
        from defensive_creature_recipes import expand as defenders
        return defenders(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "evasion_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("evasion recipes require dedicated cases for custom decisions/setup")
        from evasion_creature_recipes import expand as evaders
        return evaders(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "self_pump_creature":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("self-pump recipes require dedicated cases for custom casting decisions/setup")
        from pump_creature_recipes import expand as pumps
        return pumps(card_name, csvid, declaration, spec, variants, registry, oracle_context)
    if family == "creature_keywords":
        if dialogs or support or resolve_zones:
            raise ValueError("creature recipes require dedicated cases for custom decisions/setup")
        from creature_recipes import expand as creatures
        return creatures(card_name, csvid, declaration, spec, variants, registry)
    if family == "counter_spell":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("counterspell recipes require dedicated cases for custom decisions/setup")
        from counter_recipes import expand as counters, validate_witnesses
        validate_witnesses(oracle_context, registry)
        return counters(card_name, csvid, declaration, spec, variants, registry, oracle_context)

    if family == "recover_card":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("recovery recipes need dedicated cases for custom decisions/setup")
        from graveyard_recipes import expand as recovery
        return recovery(card_name, csvid, declaration, spec, variants, registry, oracle_context)

    if family == "damage_spell":
        if dialogs or support or resolve_zones or cast_dialogs:
            raise ValueError("damage recipes need dedicated cases for custom decisions/setup")
        from damage_recipes import expand as damage
        return damage(card_name, csvid, declaration, spec, variants, registry, oracle_context)

    if family == "sweep":
        if dialogs or support or resolve_zones:
            raise ValueError("sweeps need dedicated cases for custom decisions/setup")
        from sweep_recipes import expand as sweep
        return sweep(card_name, csvid, declaration, spec, variants, registry, oracle_context)

    if family in ("grant_creature", "aura_creature", "aura_control"):
        if dialogs or support or resolve_zones or repeat_dialogs:
            raise ValueError("ability grants require dedicated cases for custom setup/resolution")
        from grant_recipes import expand as grants
        return grants(card_name, csvid, declaration, spec, variants, registry, oracle_context)

    if family == "move_permanent":
        from movement_recipes import expand as movement
        return with_zone_choices(movement(card_name, csvid, declaration, spec, variants, registry))
    if family == "reduce_creature":
        from stat_recipes import expand as reductions
        return with_zone_choices(reductions(card_name, csvid, declaration, spec, variants, registry))
    if family == "destroy_permanent":
        if dialogs or support: raise ValueError("destruction custom setup/dialogs need dedicated authored cases")
        from destruction_recipes import expand as destruction
        return with_zone_choices(destruction(card_name, csvid, declaration, spec, variants, registry))

    # Witness characteristics are reviewed separately in test_recipes.py.
    source = card(card_name, "source", zone="hand")
    amount = spec.get("amount", 0)
    mana = spec["mana"]
    total = sum(mana)
    cases = []
    for variant in variants:
        setup = [source] + list(support)
        fixture = "stocked_zones" if variant == "snapshot" else "empty_main"
        target, recipient = None, None
        before, effect, assertions = [], [], []
        hand = 4 if fixture == "stocked_zones" else 0
        grave = 4 if fixture == "stocked_zones" else 0
        extra_draw = spec.get("draw", 0)
        life_change = (spec.get("gain_life", 0) - spec.get("self_damage", 0) - spec.get("lose_life", 0)
                       if variant != "lost_target" else 0)
        if family == "draw_cards":
            ordered = ["Forest", "Plains", "Grizzly Bears", "Forest", "Mountain", "Island", "Lightning Bolt"]
            if fixture == "empty_main":
                setup += [card(n, f"library_{i}", zone="library") for i, n in enumerate(ordered)]
                setup += [card("Hill Giant", "kept", zone="hand")]
                hand = 1
            assertions += [step("assert_zone", player=0, zone="hand", value=hand + amount),
                           step("assert_zone", player=0, zone="library", value=7 - amount),
                           step("assert_zone_card", player=0, zone="library", index=0, value=identity(ordered[amount]))]
            for n in dict.fromkeys(ordered[:amount]):
                assertions.append(step("assert_zone_contains", player=0, zone="hand", value=identity(n)))
                initial = (Counter(["Grizzly Bears", "Giant Growth", "Lightning Bolt", "Plains",
                                    "Grizzly Bears", "Giant Growth", "Forest", "Sol Ring"])[n]
                           if fixture == "stocked_zones" else 0)
                assertions.append(step("assert_hand_graveyard_total", player=0, index=identity(n),
                                       value=initial + ordered[:amount].count(n)))
            if fixture == "empty_main":
                assertions.append(step("assert_zone_contains", player=0, zone="hand", value=identity("Hill Giant")))
        elif family == "gain_life":
            life = 20
            if variant == "injured":
                setup.append(card("Lightning Bolt", "injury", zone="hand"))
                before = cast("injury", recipient=0) + [step("assert_life", player=0, value=17)]
                life = 17
                grave += 1
            assertions += [step("assert_life", player=0, value=life + amount), step("assert_life", player=1, value=20)]
        elif family == "pump_creature":
            if variant == "no_creature":
                setup += [card("Sol Ring", "artifact", player=1)]
                effect = [step("can_cast", ref="source", value=0), observe("source", "in_hand", 1),
                          observe("artifact", "in_play", 1), step("assert_mana_total", player=0, value=60)]
            else:
                target = "recipient"
                setup += [card("Grizzly Bears", target, player=int(variant == "opponent")),
                          card("Hill Giant", "unselected", player=1)]
                if variant == "lost_target":
                    effect = [step("choose_target", ref=target, player=0), step("cast", ref="source", value=1),
                              step("assert_stack", value=1), step("destroy", ref=target), step("resolve"),
                              step("assert_choices_consumed")]
                    assertions += [observe(target, "in_play", 0),
                                   step("assert_zone_contains", player=0, zone="graveyard", value=identity("Grizzly Bears"))]
                    grave += 1
                else:
                    assertions += [observe(target, "power", 2 + spec["power"]),
                                   observe(target, "toughness", 2 + spec["toughness"])]
                assertions += [observe("unselected", "power", 3), observe("unselected", "toughness", 3)]
                if variant == "friendly_cleanup":
                    assertions += [step("cleanup"), observe(target, "power", 2), observe(target, "toughness", 2)]
        else:
            if variant in ("opponent", "self"):
                recipient = int(variant == "opponent")
                assertions += [step("assert_life", player=recipient, value=20 - amount + (life_change if recipient == 0 else 0)),
                               step("assert_life", player=1 - recipient, value=20 + (life_change if recipient == 1 else 0))]
            else:
                target = "recipient"
                victim = "Llanowar Elves" if variant == "lethal" else "Shivan Dragon"
                setup += [card(victim, target, player=1), card("Hill Giant", "unselected", player=1)]
                if variant == "lost_target":
                    effect = [step("choose_target", ref=target, player=0), step("cast", ref="source", value=1),
                              step("assert_stack", value=1), step("destroy", ref=target), step("resolve"),
                              step("assert_choices_consumed")]
                if variant in ("lethal", "lost_target"):
                    assertions += [observe(target, "in_play", 0),
                                   step("assert_zone_contains", player=1, zone="graveyard", value=identity(victim))]
                else:
                    assertions += [observe(target, "in_play", 1), observe(target, "damage", amount)]
                assertions += [observe("unselected", "in_play", 1), observe("unselected", "damage", 0),
                               step("assert_life", player=1, value=20)]

        if any(k in spec for k in ("gain_life", "self_damage", "lose_life")) and recipient is None:
            assertions += [step("assert_life", player=0, value=20 + life_change)]
        if extra_draw:
            ordered = ["Forest", "Plains", "Grizzly Bears", "Forest", "Mountain", "Island", "Lightning Bolt"]
            if fixture == "empty_main":
                setup += [card(n, f"library_{i}", zone="library") for i, n in enumerate(ordered)]
            drawn = 0 if variant == "lost_target" else extra_draw
            assertions += [step("assert_zone", player=0, zone="hand", value=hand + drawn),
                           step("assert_zone", player=0, zone="library", value=7 - drawn),
                           step("assert_zone_card", player=0, zone="library", index=0, value=identity(ordered[drawn]))]
            for n in dict.fromkeys(ordered[:drawn]):
                initial = (Counter(["Grizzly Bears", "Giant Growth", "Lightning Bolt", "Plains",
                                    "Grizzly Bears", "Giant Growth", "Forest", "Sol Ring"])[n]
                           if fixture == "stocked_zones" else 0)
                assertions += [step("assert_zone_contains", player=0, zone="hand", value=identity(n)),
                               step("assert_hand_graveyard_total", player=0, index=identity(n),
                                    value=initial + ordered[:drawn].count(n))]

        if variant == "insufficient_mana":
            # can_cast queries targets, not affordability; cast exercises payment.
            actions = exact_mana([0] * 6) + [step("can_cast", ref="source", value=1),
                         step("cast", ref="source", value=0), observe("source", "in_hand", 1),
                         step("assert_mana_total", player=0, value=0), step("assert_stack", value=0)]
            if target:
                actions.append(observe(target, "damage" if family == "damage_any_target" else "power", 0 if family == "damage_any_target" else 2))
            if family == "gain_life":
                actions.append(step("assert_life", player=0, value=20))
        elif variant == "no_creature":
            actions = effect
        else:
            if not effect:
                effect = cast(target=target, recipient=recipient)
                # Choice positions describe presentation, never rules expectations.
                # A spell with an illegal sole target must not ask resolution choices.
                if dialogs:
                    index = next(i for i, s in enumerate(effect) if s["op"] == "resolve")
                    effect[index:index] = [step("choose_dialog", player=0, value=n) for n in dialogs]
            if variant == "payment":
                before += exact_mana(mana)
            actions = before + effect
            # Check payment before cleanup empties the mana pool.
            if variant in ("payment", "ordered", "gain", "survivor", "opponent", "self", "lethal"):
                if variant == "payment":
                    actions += [step("assert_mana", player=0, color=i, value=0) for i in range(6)]
                else:
                    actions += [step("assert_mana_total", player=0, value=60 - total)]
            actions += assertions + [step("assert_zone", player=0, zone="graveyard", value=grave + 1),
                                      step("assert_zone_contains", player=0, zone="graveyard", value=csvid)]
            if variant == "snapshot":
                # Caller-owned snapshot must survive intervening AI backup/restore.
                actions = [step("capture")] + actions + [step("record_state"), step("ai_roundtrip"), step("restore")] + effect + assertions + [step("assert_recorded_state")]
        if variant in ("insufficient_mana", "no_creature"):
            if any(k in spec for k in ("gain_life", "self_damage", "lose_life")):
                actions += [step("assert_life", player=0, value=20), step("assert_life", player=1, value=20)]
            if extra_draw:
                actions += [step("assert_zone", player=0, zone="library", value=7),
                            step("assert_zone", player=0, zone="hand", value=hand + 1)]
        cases.append(dict(name=f"Recipe_{csvid}_{family}_{variant}", card=card_name, fixture=fixture,
                          setup=setup, steps=actions, seed=123,
                          _recipe=dict(family=family, version=version, variant=variant,
                                       **({"params": declaration["params"], "oracle_text": declaration["oracle_text"]}
                                          if version == 2 else {}),
                                       **({"resolve_dialogs": dialogs} if dialogs else {}),
                                       **({"setup": support} if support else {}))))
    return with_zone_choices(cases)
