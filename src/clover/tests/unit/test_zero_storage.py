#!/usr/bin/python3
########################################################################################
# test_zero_storage.py - Unit tests for zero-storage (`battery: false`) scenarios.     #
########################################################################################
"""
test_zero_storage.py - Unit tests verifying `battery: false` zero-storage handling.

"""

import argparse
import unittest
from unittest import mock

import pandas as pd

from ...__utils__ import (
    ColumnHeader,
    DieselMode,
    DieselScenario,
    DistributionNetwork,
    HOURS_PER_YEAR,
    InputFileError,
    OperatingMode,
    ResourceType,
    Scenario,
    Simulation,
    SystemDetails,
)
from ...optimisation.__utils__ import (
    Optimisation,
    SolarSystemSize,
    StorageSystemSize,
    TankSize,
)
from ...optimisation.single_line_simulation import single_line_simulation
from ...simulation import energy_system
from ...simulation.__utils__ import check_scenario
from ...simulation.storage_utils import Battery


def _make_scenario(*, battery: bool) -> Scenario:
    """Build a minimal electric-only :class:`Scenario`."""

    return Scenario(
        battery=battery,
        demands=mock.MagicMock(),
        desalination_scenario=None,
        diesel_scenario=DieselScenario(backup_threshold=None, mode=DieselMode.DISABLED),
        distribution_network=DistributionNetwork.DC,
        fixed_inverter_size=False,
        grid=True,
        grid_type="default",
        hot_water_scenario=None,
        name="zero_storage_test",
        prioritise_self_generation=True,
        pv=False,
        pv_d=False,
        pv_t=False,
        resource_types={ResourceType.ELECTRIC},
    )


def _make_args(*, storage_size: object = None) -> argparse.Namespace:
    """Build a minimal CLI namespace for :func:`check_scenario`."""

    return argparse.Namespace(
        clean_water_pvt_system_size=None,
        hot_water_pvt_system_size=None,
        pv_system_size=None,
        storage_size=storage_size,
    )


def _make_battery() -> Battery:
    """Build a representative :class:`Battery` instance."""

    return Battery(
        capacity=1.0,
        charge_rate=1.0,
        conversion_in=0.95,
        conversion_out=0.95,
        cycle_lifetime=1000,
        discharge_rate=1.0,
        leakage=0.0,
        lifetime_loss=0.2,
        maximum_charge=1.0,
        minimum_charge=0.2,
        name="default_battery",
        storage_unit=1.0,
        storage_unit_overrided=False,
    )


class TestZeroStorageScenario(unittest.TestCase):
    """Unit tests for `battery: false` validation, simulation, and optimisation."""

    def setUp(self) -> None:
        """Set up reusable mocks."""

        super().setUp()
        self.logger = mock.MagicMock()

    def test_check_scenario_allows_battery_false_without_battery_or_cli_size(
        self,
    ) -> None:
        """`battery: false` passes validation when `--storage-size` and battery are None."""

        minigrid = mock.MagicMock(battery=None, clean_water_tank=None)
        scenario = _make_scenario(battery=False)
        check_scenario(
            self.logger,
            minigrid,
            OperatingMode.SIMULATION,
            _make_args(storage_size=None),
            scenario,
        )

    def test_check_scenario_rejects_battery_false_with_cli_storage_size(self) -> None:
        """`battery: false` rejects `--storage-size` on the CLI."""

        minigrid = mock.MagicMock(battery=None, clean_water_tank=None)
        scenario = _make_scenario(battery=False)
        with self.assertRaises(InputFileError):
            check_scenario(
                self.logger,
                minigrid,
                OperatingMode.SIMULATION,
                _make_args(storage_size=0.0),
                scenario,
            )

    def test_check_scenario_rejects_battery_true_without_minigrid_battery(self) -> None:
        """`battery: true` requires a battery definition on the minigrid."""

        minigrid = mock.MagicMock(battery=None, clean_water_tank=None)
        scenario = _make_scenario(battery=True)
        with self.assertRaises(InputFileError):
            check_scenario(
                self.logger,
                minigrid,
                OperatingMode.SIMULATION,
                _make_args(storage_size=0.0),
                scenario,
            )

    def test_run_simulation_battery_false_matches_zero_storage(self) -> None:
        """`run_simulation` with `battery: false` matches `battery: true` at size 0."""

        hours = HOURS_PER_YEAR
        grid_profile = pd.DataFrame([1.0] * hours)
        kerosene_usage = pd.DataFrame([0.0] * hours)
        total_electric_load = pd.DataFrame([0.5] * hours)
        location = mock.MagicMock(max_years=1)
        population_df = pd.DataFrame([10.0] * hours)

        minigrid_with_battery = mock.MagicMock(
            battery=_make_battery(),
            clean_water_tank=None,
            dc_to_ac_conversion_efficiency=0.95,
            dc_to_dc_conversion_efficiency=0.95,
            dc_transmission_efficiency=0.95,
            hot_water_tank=None,
            pv_panels=[],
            pvt_panel=None,
            pvt_panels=[],
        )
        minigrid_without_battery = mock.MagicMock(
            battery=None,
            clean_water_tank=None,
            dc_to_ac_conversion_efficiency=0.95,
            dc_to_dc_conversion_efficiency=0.95,
            dc_transmission_efficiency=0.95,
            hot_water_tank=None,
            pv_panels=[],
            pvt_panel=None,
            pvt_panels=[],
        )

        common_kwargs = {
            "clean_water_pvt_size": 0,
            "conventional_cw_source_profiles": None,
            "converters": {},
            "disable_tqdm": True,
            "grid_profile": grid_profile,
            "hot_water_pvt_size": 0,
            "irradiance_data": {},
            "kerosene_usage": kerosene_usage,
            "location": location,
            "logger": self.logger,
            "number_of_cw_tanks": 0,
            "number_of_hw_tanks": 0,
            "pv_power_produced": {},
            "pv_sizes": {},
            "simulation": Simulation(end_year=1, start_year=0),
            "temperature_data": {},
            "total_loads": {
                ResourceType.CLEAN_WATER: None,
                ResourceType.ELECTRIC: total_electric_load,
                ResourceType.HOT_CLEAN_WATER: None,
            },
            "wind_speed_data": None,
        }

        with mock.patch.object(
            energy_system, "population_hourly", return_value=population_df
        ), mock.patch.object(
            energy_system,
            "compute_processed_load_profile",
            side_effect=lambda _scenario, load: load,
        ):
            _, perf_disabled, details_disabled = energy_system.run_simulation(
                electric_storage_size=None,
                minigrid=minigrid_without_battery,
                scenario=_make_scenario(battery=False),
                **common_kwargs,
            )
            _, perf_zero, details_zero = energy_system.run_simulation(
                electric_storage_size=0.0,
                minigrid=minigrid_with_battery,
                scenario=_make_scenario(battery=True),
                **common_kwargs,
            )

        pd.testing.assert_frame_equal(perf_disabled, perf_zero)
        self.assertEqual(details_disabled.initial_storage_size, 0.0)
        self.assertEqual(details_disabled.final_storage_size, 0.0)
        self.assertEqual(
            details_disabled.initial_storage_size, details_zero.initial_storage_size
        )
        self.assertEqual(
            details_disabled.final_storage_size, details_zero.final_storage_size
        )
        self.assertTrue(
            (perf_disabled[ColumnHeader.ELECTRICITY_FROM_STORAGE.value] == 0).all()
        )
        self.assertTrue(
            (perf_disabled[ColumnHeader.HOURLY_STORAGE_PROFILE.value] == 0).all()
        )
        self.assertTrue((perf_disabled[ColumnHeader.BATTERY_HEALTH.value] == 0).all())

    def test_run_simulation_battery_true_without_battery_raises(self) -> None:
        """`run_simulation` raises InputFileError when `battery: true` has no battery."""

        minigrid = mock.MagicMock(battery=None)
        with self.assertRaises(InputFileError):
            energy_system.run_simulation(
                clean_water_pvt_size=0,
                conventional_cw_source_profiles=None,
                converters={},
                disable_tqdm=True,
                electric_storage_size=0.0,
                grid_profile=None,
                hot_water_pvt_size=0,
                irradiance_data={},
                kerosene_usage=pd.DataFrame([0.0]),
                location=mock.MagicMock(max_years=1),
                logger=self.logger,
                minigrid=minigrid,
                number_of_cw_tanks=0,
                number_of_hw_tanks=0,
                pv_power_produced={},
                pv_sizes={},
                scenario=_make_scenario(battery=True),
                simulation=Simulation(end_year=1, start_year=0),
                temperature_data={},
                total_loads={
                    ResourceType.CLEAN_WATER: None,
                    ResourceType.ELECTRIC: pd.DataFrame([0.0]),
                    ResourceType.HOT_CLEAN_WATER: None,
                },
                wind_speed_data=None,
            )

    def test_single_line_simulation_skips_storage_expansion_when_battery_false(
        self,
    ) -> None:
        """`single_line_simulation` does not expand storage when `battery: false`."""

        scenario = _make_scenario(battery=False)
        optimisation = Optimisation(
            optimisation_criteria={},
            scenario=scenario,
            threshold_criteria={},
        )
        system_details = SystemDetails(
            diesel_capacity=0.0,
            end_year=1,
            final_converter_sizes={},
            final_cw_pvt_size=None,
            final_hw_pvt_size=None,
            final_num_buffer_tanks=None,
            final_num_clean_water_tanks=None,
            final_num_hot_water_tanks=None,
            final_pv_sizes={"default_pv": 5.0},
            final_storage_size=0.0,
            initial_converter_sizes={},
            initial_cw_pvt_size=None,
            initial_hw_pvt_size=None,
            initial_num_buffer_tanks=None,
            initial_num_clean_water_tanks=None,
            initial_num_hot_water_tanks=None,
            initial_pv_sizes={"default_pv": 5.0},
            initial_storage_size=0.0,
            required_feedwater_sources=None,
            start_year=0,
        )
        potential_system = mock.MagicMock(system_details=system_details)
        storage_size = StorageSystemSize(max=0, min=0, step=1)

        with mock.patch(
            "clover.optimisation.single_line_simulation.recursive_iteration"
        ) as mock_recursive, mock.patch.object(
            energy_system, "run_simulation"
        ) as mock_run:
            _, _, _, _, _, _, updated_storage_size, appraisals = single_line_simulation(
                conventional_cw_source_profiles=None,
                converter_sizes={},
                cw_pvt_size=SolarSystemSize(),
                cw_tanks=TankSize(),
                converters={},
                disable_tqdm=True,
                end_year=1,
                finance_inputs={},
                ghg_inputs={},
                grid_profile=None,
                hw_pvt_size=SolarSystemSize(),
                hw_tanks=TankSize(),
                irradiance_data={},
                kerosene_usage=pd.DataFrame(),
                location=mock.MagicMock(),
                logger=self.logger,
                minigrid=mock.MagicMock(battery=None),
                optimisation=optimisation,
                potential_system=potential_system,
                previous_system=None,
                pv_system_size=SolarSystemSize(max=10, min=0, step=1),
                start_year=0,
                storage_size=storage_size,
                temperature_data={},
                total_loads={},
                total_solar_pv_power_produced={},
                wind_speed_data=None,
                yearly_electric_load_statistics=pd.DataFrame(),
            )

        mock_recursive.assert_not_called()
        mock_run.assert_not_called()
        self.assertEqual(updated_storage_size.max, 0)
        self.assertEqual(appraisals, [])
