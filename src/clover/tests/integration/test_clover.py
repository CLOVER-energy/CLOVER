#!/usr/bin/python3.10
########################################################################################
# test_clover.py - Integration tests for CLOVER.                                       #
#                                                                                      #
# Author: Ben Winchester, Phil Sandwell                                                #
# Copyright: Ben Winchester, 2022                                                      #
# Date created: 08/03/2022                                                             #
# License: Open source                                                                 #
########################################################################################
"""
test_clover.py - Integration tests for the CLOVER Python package.

CLOVER is constantly under development by researchers, NGOs, and private companies. To
ensure reproducibility across different branches and versions of CLOVER, the integration
tests below are run as part of the enforcement which is carried out when contributing to
CLOVER. They also provide a useful tool for ensuring that any changes made locally do
not affect the overall running of the code.

"""

import os
import random
<<<<<<< HEAD
=======
import time
>>>>>>> master
import unittest

import json
import shutil
import stat
import uuid

from contextlib import contextmanager
from typing import Any, Generator

import pytest
import yaml

from pytest import fixture, TempPathFactory

from clover.fileparser import INPUTS_DIRECTORY, SCENARIO_INPUTS_FILE

from ...__main__ import main as clover_main
<<<<<<< HEAD
from ...__utils__ import (
    get_locations_foldername,
    PrioritisationStrategy,
    RAW_CLOVER_PATH,
)
=======
from ...__utils__ import LOCATIONS_FOLDER_NAME, RAW_CLOVER_PATH
>>>>>>> master

# Default PV panel name:
#    Name to use for the default PV panel.
DEFAULT_PV_PANEL_NAME: str = "default_pv"

# Integration folder name:
#   The name of the integration tests folder.
INTEGRATION_FOLDER_NAME: str = "integration"

# Temp location folder name:
#   The name of the temporary location folder.
TEMP_LOCATION_FOLDER_NAME: str = "temp_location"

# Tests folder name:
#   The name of the tests folders.
TESTS_FOLDER_NAME: str = "tests"

# Temp location path:
#   The path to the temporary location folder for the integration tests to use.
TEMP_LOCATION_PATH: str = os.path.join(
    RAW_CLOVER_PATH,
    TESTS_FOLDER_NAME,
    INTEGRATION_FOLDER_NAME,
    TEMP_LOCATION_FOLDER_NAME,
)


@contextmanager
def mocked_global_settings_yaml() -> Generator[None, None, None]:
    """
    Allows for a mocked global-settings YAML file with alternative start and end years.

    """

    # Copy the file for use later
    shutil.copy2(
        (global_settings_yaml_filename := "global_settings.yaml"),
        (
            copied_global_settings_filename := f"global_settings_{str(random.random()).split('.')[1]}.yaml"
        ),
    )

    # Replace the start and end years
    try:
        with open(global_settings_yaml_filename, "r", encoding="UTF-8") as f:
            filedata = yaml.safe_load(f)

        filedata["start_year"] = 2007
        filedata["end_year"] = 2016

        with open(global_settings_yaml_filename, "w", encoding="UTF-8") as f:
            yaml.dump(filedata, f)

        yield
    # Ensure that the original file is restored so user settings are not impacted.
    finally:
        shutil.copy2(copied_global_settings_filename, global_settings_yaml_filename)
        try:
            os.remove(copied_global_settings_filename)
        except FileNotFoundError:
            pass


def _recursive_updater(
    dictionary: dict[Any, Any], update_key: list[Any], value: Any
) -> None:
    """
    Helper function for recusively nested dictionaries.

    Several of the input files that CLOVER uses are parsed into Python dictionaries. In
    order to update fields within these files whilst generating new locations, this
    helper function takes in the dictionary, the value that needs to be updated, and a
    list of keys, each at a successively deeper level, that specify the path to the
    key-value pair that needs updating.

    E.G., if we want to update
    {
        "fruits": {
            "apples": 5
        }
    }
    with a new value of 10, this function would take in
    - dictionary: {"fruits": {"apples": 5}},
    - update_key: ["fruits", "apples"]
    - value: 10
    where the `update_key` variables has provided the path to the variable.

    Inputs:
        - dictionary:
            The dictionary to update.
        - update_key:
            The `list` of keys specifying what to update at each level.
        - value:
            The value to update.

    """

    # Update the value if there are no more levels of depth to go to.
    if len(update_key) == 1:
        dictionary[update_key[0]] = value
        return

    # Otherwise, go one level deeper.
    this_key = update_key.pop(0)
    _recursive_updater(dictionary[this_key], update_key, value)
    return


class _BaseTest(unittest.TestCase):
    """
    Base test class for integration tests.

    .. attribute:: args
        Command-line arguments to be passed to CLOVER.

    .. attribute:: output_name
        The name of the output directory into which CLOVER should save its outputs.

    .. attribute:: temp_location_name
        The name of the temporary location.

    .. attribute:: temp_location_path
        The path to the temporary location.

    """

    def setUp(self, _temporary_location_dir: str | None = None) -> None:
        """
        Setup function for the base test case.

        This function copies over the temporary location directory to be used as a
        location by CLOVER.

        """

<<<<<<< HEAD
        self.temp_location_name: str = f"{TEMP_LOCATION_FOLDER_NAME}_{uuid.uuid4()}"
=======
        self.temp_location_name: str = (
            f"{TEMP_LOCATION_FOLDER_NAME}_"
            + f"{time.ctime().replace(' ', '_').replace(':', '_').replace('__', '_')}"
            + f"{random.random()}".split(".")[1]
        )
>>>>>>> master
        self.temp_location_path: str = os.path.join(
            (locations_foldername := get_locations_foldername()),
            self.temp_location_name,
        )
        self.output_name: str = "test_output"

        if os.path.isdir(self.temp_location_path):
            raise Exception(
                f"Temporary location, {self.temp_location_name}, already exists."
            )

        # Copy the temporary location to CLOVER's locations folder, saving the name.
        os.makedirs(locations_foldername, exist_ok=True)
        # os.makedirs(self.temp_location_path, exist_ok=True)
        shutil.copytree(TEMP_LOCATION_PATH, self.temp_location_path)

        # Store these arguments for use when calling CLOVER.
        self.args = [
            "--location",
            self.temp_location_name,
            "--output",
            self.output_name,
        ]

    def tearDown(self) -> None:
        """
        Teardown function for the base test case.

        This function cleans up the temporary location.

        """

        try:
            if os.path.isdir(self.temp_location_path):
                shutil.rmtree(self.temp_location_path)
        except PermissionError:
            os.chmod(self.temp_location_path, stat.S_IWUSR)
            for root, dirs, files in os.walk(self.temp_location_path):
                for sub_dir in dirs:
                    os.chmod(os.path.join(root, sub_dir), stat.S_IWUSR)

            if os.path.isdir(self.temp_location_path):
                shutil.rmtree(self.temp_location_path)


class SimulationTests(_BaseTest):  # pylint: disable=too-many-public-methods
    """
    Tests of CLOVER's simulation functionality.

    """

    def setUp(self):
        """
        Setup function containing additional setup for running simulation tests.

        This function adds arguments which are specific to running simulations.

        """

        super().setUp()
        self.args.extend(["--simulation", "--analyse", "--skip-plots"])

    def _update_scenario_file(self, key: str | list[str], value: bool | str) -> None:
        """
        Updates the scenario file within the temporary location.

        Inputs:
            - key:
                The key to update within the file.
            - value:
                The value to update it with.

        """

        scenario_inputs_filepath = os.path.join(
            self.temp_location_path, INPUTS_DIRECTORY, SCENARIO_INPUTS_FILE
        )
        with open(scenario_inputs_filepath, "r") as f:
            scenario_inputs = yaml.safe_load(f)

        # If just one level of depth is needed, update the variable.
        if isinstance(key, str):
            scenario_inputs["scenarios"][0][key] = value
        # Otherwise, recursively update the depth.
        else:
            _recursive_updater(scenario_inputs["scenarios"][0], key, value)

        with open(scenario_inputs_filepath, "w") as f:
            yaml.dump(scenario_inputs, f)

    def _run_clover_simulation(
        self,
        diesel: bool,
        grid: bool,
        pv: bool,
        storage: bool,
        *,
        prioritisation_strategy: PrioritisationStrategy,
        pv_size: float | None = None,
        storage_size: float | None = None,
    ) -> dict[str, Any]:
        """
        Wrapper to run a CLOVER simulation.

        """

        clover_args = self.args

        # Update the scenario file accordingly.
        self._update_scenario_file(
            ["diesel", "mode"], "backup" if diesel else "disabled"
        )
        self._update_scenario_file("grid", grid)
        self._update_scenario_file(
            "prioritisation_strategy", prioritisation_strategy.value
        )
        self._update_scenario_file("pv", pv)
        # self._update_scenario_file("storage", storage) # < Will be enabled under #70.

        # Append CLI arguments as necessary for the simulation.
        if pv:
            if pv_size is None:
                raise Exception(
                    "Cannot run a CLOVER test simulation with PV but no pv size "
                    "specified."
                )
            clover_args.extend(["--pv-system-size", str(pv_size)])

        if storage:
            if storage_size is None:
                raise Exception(
                    "Cannot run a CLOVER test simulation with PV but no pv size "
                    "specified."
                )
            clover_args.extend(["--storage-size", str(storage_size)])
        # This else block will be removed under #70.
        else:
            clover_args.extend(["--storage-size", "0"])

        # Call CLOVER with these arguments.
        with mocked_global_settings_yaml():
            clover_main(clover_args)

        # Return the parsed output info file information.
        output_file_name: str = os.path.join(
            self.temp_location_path,
            "outputs",
            "simulation_outputs",
            self.output_name,
            "info_file.json",
        )
        if not os.path.isfile(output_file_name):
            self.fail("CLOVER simulation failed to produce an output info_file.json.")

        with open(os.path.join(output_file_name), "r") as f:
            info_file_data: dict[str, Any] = json.load(f)

        return info_file_data

    def _check_output(  # pylint: disable=too-many-locals
        self,
        info_file_data: dict[str, Any],
        *,
        average_daily_diesel: float,
        average_daily_grid_energy: float,
        average_daily_grid_times: float,
        average_daily_renewables_energy: float,
        average_daily_storage_energy: float,
        blackouts: float,
        cumulative_cost: float,
        cumulative_ghgs: float,
        cumulative_pv_generation: float,
        diesel_capacity: float,
        diesel_times: float,
        final_pv_size: float,
        final_storage_size: float,
        initial_pv_size: float,
        initial_storage_size: float,
        lcue: float,
        renewables_fraction: float,
        unmet_energy_fraction: float,
    ) -> None:
        """
        Checks the output file produced by the CLOVER simulation.

        Inputs:
            - info_file_Data:
                The data as parsed by the output input-file generated by CLOVER.
            - average_daily_diesel:
                The average energy that was supplied, per day, by the backup diesel
                generators.
            - average_daily_grid_energy:
                The average energy that was supplied, per day, by the grid.
            - average_daily_grid_times:
                The average portion of the time, per day, for which the grid was
                available and supplying poiwer.
            - average_daily_renewables_energy:
                The average energy that was supplied, per day, by renewables.
            - average_daily_storage_energy:
                The average energy that was supplied, per day, by the energy storage
                system.
            - balckouts:
                The fraction of the time for which the system experienced a blackout.
            - cumulative_cost:
                The cumulative cost of the system, measured in USD.
            - cumulative_ghgs:
                The total GHGs that were generated.
            - cumulative_pv_generation:
                The total amount of energy, in kWh, that the PV system generated.
            - diesel_capacity:
                The capacity of the backup diesel generator installed, in kW.
            - diesel_times:
                The fraction of the time for which the diesel generator was running.
            - final_pv_size:
                The final size, in PV units, of the PV system installed.
            - final_storage_size:
                The final size, in kWh, of the storage system installed.
            - initial_pv_size:
                The initial size, in PV units, of the PV system installed.
            - initial_storage_size:
                The initial size, in kWh, of the storage system installed.
            - lcue:
                The levilised cost of energy that was used by the system.
            - renewables_fraction:
                The fraction of used energy that was generated by renewables.
            - unmet_energy_fraction:
                The fraction of all energy demand which went unmet.

        """

        # Check appraisal criteria
        self.assertEqual(
            info_file_data["simulation_1"]["system_appraisal"]["criteria"]["blackouts"],
            blackouts,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["system_appraisal"]["criteria"][
                "cumulative_cost"
            ],
            cumulative_cost,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["system_appraisal"]["criteria"][
                "cumulative_ghgs"
            ],
            cumulative_ghgs,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["system_appraisal"]["criteria"]["lcue"],
            lcue,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["system_appraisal"]["criteria"][
                "renewables_fraction"
            ],
            renewables_fraction,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["system_appraisal"]["criteria"][
                "unmet_electricity_fraction"
            ],
            unmet_energy_fraction,
        )

        # Check diesel parameters
        self.assertEqual(
            info_file_data["simulation_1"]["analysis_results"][
                "Average daily diesel energy supplied / kWh"
            ],
            average_daily_diesel,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["analysis_results"]["Diesel times"],
            diesel_times,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["diesel_capacity"], diesel_capacity
        )

        # Check grid parameters
        self.assertEqual(
            info_file_data["simulation_1"]["analysis_results"][
                "Average daily grid energy supplied / kWh"
            ],
            average_daily_grid_energy,
        )
        # Check that the grid times are not included if no grid is present.
        if average_daily_grid_times == 0:
            self.assertNotIn(
                "Average grid availability / hours/day",
                info_file_data["simulation_1"]["analysis_results"],
            )
        else:
            self.assertEqual(
                info_file_data["simulation_1"]["analysis_results"][
                    "Average grid availability / hours/day"
                ],
                average_daily_grid_times,
            )

        # Check PV parameters
        self.assertEqual(
            info_file_data["simulation_1"]["analysis_results"][
                "Average daily renewables energy used / kWh"
            ],
            average_daily_renewables_energy,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["analysis_results"][
                "Cumulative pv generation / kWh/kWp"
            ],
            cumulative_pv_generation,
        )
        self.assertEqual(info_file_data["simulation_1"]["final_pv_size"], final_pv_size)
        self.assertEqual(
            info_file_data["simulation_1"]["initial_pv_size"], initial_pv_size
        )

        # Check storage parameters
        self.assertEqual(
            info_file_data["simulation_1"]["analysis_results"][
                "Average daily stored energy supplied / kWh"
            ],
            average_daily_storage_energy,
        )
        self.assertEqual(
            info_file_data["simulation_1"]["final_storage_size"], final_storage_size
        )
        self.assertEqual(
            info_file_data["simulation_1"]["initial_storage_size"], initial_storage_size
        )

    # @unittest.skip("Work in progress")
    @pytest.mark.integtest
    def test_grid_prioritise_diesel_grid_pv_and_storage(self):
        """
        Tests the case with diesel, grid, PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=3.901,  # 3.893
            average_daily_storage_energy=7.159,  # 7.52
            blackouts=0.030,  # 0.029
            cumulative_cost=41671.696,  # 41641.481
            cumulative_ghgs=85268.652,  # 84941.765
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=21.333,  # 21.34
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.631,  # 1.601
            renewables_fraction=0.605,  # 0.605
            unmet_energy_fraction=0.033,  # 0.031
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_grid_and_pv(self):
        """
        Tests the case with diesel, grid and PV.

        The test simulation uses:
            - a PV system size of 20 kWP.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=6.608,  # 6.568
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=3.901,  # 3.893
            average_daily_storage_energy=0.0,
            blackouts=0.1,
            cumulative_cost=36774.941,  # 36765.596
            cumulative_ghgs=109913.879,  # 109899.46
            cumulative_pv_generation=36685.0,
            diesel_capacity=3.0,
            diesel_times=0.202,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=1.431,  # 1.435
            renewables_fraction=0.22,
            unmet_energy_fraction=0.062,
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_grid_and_storage(self):
        """
        Tests the case with diesel, grid and storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=11.209,  # 11.149
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.005,
            blackouts=0.097,  # 0.099
            cumulative_cost=33395.374,  # 33356.64
            cumulative_ghgs=42730.908,  # 42639.989
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.513,  # 0.511
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=1.322,  # 1.326
            renewables_fraction=0.0,
            unmet_energy_fraction=0.025,  # 0.026
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_and_grid(self):
        """
        Tests the case with diesel and grid.

        The test simulation uses no PV or storage.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=11.213,  # 11.153
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.0,
            blackouts=0.098,  # 0.1
            cumulative_cost=22403.133,  # 22364.081
            cumulative_ghgs=39348.293,  # 39240.849
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.513,  # 0.511
            final_pv_size=0.0,
            final_storage_size=0.0,
            initial_pv_size=0.0,
            initial_storage_size=0.0,
            lcue=0.887,  # 0.888
            renewables_fraction=0.0,
            unmet_energy_fraction=0.025,  # 0.026
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_pv_and_storage(self):
        """
        Tests the case with diesel, PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=2.198,  # 2.116
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=9.32,  # 9.807
            blackouts=0.1,
            cumulative_cost=44817.766,  # 44776.209
            cumulative_ghgs=96277.372,  # 96155.431
            cumulative_pv_generation=36685.0,
            diesel_capacity=3.0,
            diesel_times=0.074,  # 0.071
            final_pv_size=19.0,
            final_storage_size=20.225,  # 20.227
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.801,  # 1.756
            renewables_fraction=0.873,  # 0.881
            unmet_energy_fraction=0.083,  # 0.084
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_and_pv(self):
        """
        Tests the case with diesel and PV.

        The test simulation uses:
            - a PV system size of 20.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=12.247,  # 12.193
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=0.0,
            blackouts=0.1,
            cumulative_cost=40132.767,  # 40115.731
            cumulative_ghgs=108591.585,  # 108591.131
            cumulative_pv_generation=36685.0,
            diesel_capacity=3.0,
            diesel_times=0.443,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=1.546,  # 1.55
            renewables_fraction=0.322,
            unmet_energy_fraction=0.044,  # 0.045
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_and_storage(self):
        """
        Tests the case with diesel and storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=18.489,  # 18.43
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.006,
            blackouts=0.098,
            cumulative_cost=38854.361,  # 38831.366
            cumulative_ghgs=48260.038,  # 48163.701
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.901,
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=1.534,  # 1.538
            renewables_fraction=0.0,
            unmet_energy_fraction=0.021,
        )

    @pytest.mark.integtest
    def test_grid_prioritise_diesel_only(self):
        """
        Tests the case with diesel only.

        The test simulation uses no PV or storage.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=18.494,  # 18.435
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.0,
            blackouts=0.099,
            cumulative_cost=27865.705,  # 27843.344
            cumulative_ghgs=44895.028,  # 4490
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.901,  # 0.902
            final_pv_size=0.0,
            final_storage_size=0.0,
            initial_pv_size=0.0,
            initial_storage_size=0.0,
            lcue=1.100,  # 1.103
            renewables_fraction=0.0,
            unmet_energy_fraction=0.021,
        )

    @pytest.mark.integtest
    def test_grid_prioritise_grid_pv_and_storage(self):
        """
        Tests the case with grid, PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=3.901,  # 3.893
            average_daily_storage_energy=7.159,  # 7.52
            blackouts=0.03,  # 0.029
            cumulative_cost=41671.696,  # 41641.481
            cumulative_ghgs=85268.652,  # 84941.765
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=21.333,  # 21.34
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.631,  # 1.601
            renewables_fraction=0.605,  # 0.613
            unmet_energy_fraction=0.033,  # 0.031
        )

    @pytest.mark.integtest
    def test_grid_prioritise_grid_and_pv(self):
        """
        Tests the case with grid and PV.

        The test simulation uses:
            - a PV system size of 20 kWP.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=3.901,  # 3.893
            average_daily_storage_energy=0.0,
            blackouts=0.302,
            cumulative_cost=43894.787,  # 43894.013
            cumulative_ghgs=195432.737,  # 195403.455,
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=1.983,  # 1.987
            renewables_fraction=0.351,
            unmet_energy_fraction=0.412,  # 0.411
        )

    @pytest.mark.integtest
    def test_grid_prioritise_grid_and_storage(self):
        """
        Tests the case with grid and storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.005,
            blackouts=0.61,
            cumulative_cost=38565.893,  # 38565.669
            cumulative_ghgs=133929.347,  # 133907.16
            cumulative_pv_generation=0.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=2.495,  # 2.501
            renewables_fraction=0.001,
            unmet_energy_fraction=0.618,
        )

    @pytest.mark.integtest
    def test_grid_prioritise_grid_only(self):
        """
        Tests the case with only grid.

        The test simulation uses no PV or storage.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.0,
            blackouts=0.611,
            cumulative_cost=27585.625,  # 27585.402
            cumulative_ghgs=130651.917,  # 130629.73
            cumulative_pv_generation=0.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=0.0,
            final_storage_size=0.0,
            initial_pv_size=0.0,
            initial_storage_size=0.0,
            lcue=1.390,  # 1.393
            renewables_fraction=0.0,
            unmet_energy_fraction=0.618,
        )

    @pytest.mark.integtest
    def test_grid_prioritise_pv_and_storage(self):
        """
        Tests the case with PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            False,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
            storage_size=25,
        )

        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=9.320,  # 9.807
            blackouts=0.174,  # 0.171
            cumulative_cost=44329.094,  # 44260.245
            cumulative_ghgs=102560.78,  # 101882.52
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=20.225,  # 20.227
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.930,  # 1.87
            renewables_fraction=1.0,
            unmet_energy_fraction=0.199,  # 0.196
        )

    @pytest.mark.integtest
    def test_grid_prioritise_pv_only(self):
        """
        Tests the case with only PV.

        The test simulation uses:
            - a PV system size of 20 kWP.

        """

        info_file_data = self._run_clover_simulation(
            False,
            False,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=0.0,
            blackouts=0.543,
            cumulative_cost=51804.581,  # 51805.298,
            cumulative_ghgs=254995.885,  # 255001.055
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=3.811,  # 3.816
            renewables_fraction=1.0,
            unmet_energy_fraction=0.692,
        )

    @pytest.mark.integtest
    def test_grid_prioritise_storage_only(self):
        """
        Tests the case with only storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            False,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.006,
            blackouts=0.999,
            cumulative_cost=46513.247,  # 46512.623
            cumulative_ghgs=193806.71,  # 193802.42
            cumulative_pv_generation=0.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=2420.920,  # 2315.347
            renewables_fraction=1.0,
            unmet_energy_fraction=1.0,
        )

    # @unittest.skip("No need to test scenario with no power generation sources.")
    @pytest.mark.integtest
    @pytest.mark.skip("No renewable assets")
    def test_grid_prioritise_no_diesel_no_grid_no_pv_no_storage(self):
        """
        Tests the case with diesel, grid, PV and storage.

        The test simulation uses no PV or storage.

        """

        _ = self._run_clover_simulation(
            False,
            False,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.GRID_PRIORITISATION,
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_grid_pv_and_storage(self):
        """
        Tests the case with diesel, grid, PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=1.903,  # 1.894,  # 5.288
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=9.32,  # 7.516
            blackouts=0.087,  # 0.029
            cumulative_cost=42710.899,  # 43051.376,  # 41618.403
            cumulative_ghgs=88822.543,  # 92127.493,  # 82405.975
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=20.225,  # 21.342
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.737,  # 1.738,  # 1.6
            renewables_fraction=0.888,  # 0.889,  # 0.716
            unmet_energy_fraction=0.098,  # 0.099,  # 0.032
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_grid_and_pv(self):
        """
        Tests the case with diesel, grid and PV.

        The test simulation uses:
            - a PV system size of 20 kWP.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=6.608,  # 6.568
            average_daily_grid_energy=5.303,  # 5.288
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=0.0,
            blackouts=0.1,
            cumulative_cost=36748.979,  # 36739.659
            cumulative_ghgs=107347.467,  # 107334.74
            cumulative_pv_generation=36685.0,
            diesel_capacity=3.0,
            diesel_times=0.202,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=1.430,  # 1.434
            renewables_fraction=0.328,  # 0.329
            unmet_energy_fraction=0.062,
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_grid_and_storage(self):
        """
        Tests the case with diesel, grid and storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=11.210,  # 11.149
            average_daily_grid_energy=7.211,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.006,  # 0.005
            blackouts=0.098,  # 0.099
            cumulative_cost=33394.400,  # 33356.64
            cumulative_ghgs=42716.282,  # 42639.989
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.513,  # 0.511
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=1.323,  # 1.326
            renewables_fraction=0.0,
            unmet_energy_fraction=0.025,  # 0.026
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_and_grid(self):
        """
        Tests the case with diesel and grid.

        The test simulation uses no PV or storage.

        """

        info_file_data = self._run_clover_simulation(
            True,
            True,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=11.213,  # 11.153
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.0,
            blackouts=0.098,  # 0.1
            cumulative_cost=22403.133,  # 22364.081
            cumulative_ghgs=39348.293,  # 39240.849
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.513,  # 0.511
            final_pv_size=0.0,
            final_storage_size=0.0,
            initial_pv_size=0.0,
            initial_storage_size=0.0,
            lcue=0.887,  # 0.888
            renewables_fraction=0.0,
            unmet_energy_fraction=0.025,  # 0.026
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_pv_and_storage(self):
        """
        Tests the case with diesel, PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=2.198,  # 2.116
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=9.32,  # 9.807
            blackouts=0.1,
            cumulative_cost=44817.766,  # 44776.209
            cumulative_ghgs=96277.372,  # 96155.431
            cumulative_pv_generation=36685.0,
            diesel_capacity=3.0,
            diesel_times=0.074,  # 0.071
            final_pv_size=19.0,
            final_storage_size=20.225,  # 20.227
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.801,  # 1.756
            renewables_fraction=0.873,  # 0.881
            unmet_energy_fraction=0.083,  # 0.084
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_and_pv(self):
        """
        Tests the case with diesel and PV.

        The test simulation uses:
            - a PV system size of 20.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=12.247,  # 12.193
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=0.0,
            blackouts=0.1,
            cumulative_cost=40132.767,  # 40115.731
            cumulative_ghgs=108591.585,  # 108591.131
            cumulative_pv_generation=36685.0,
            diesel_capacity=3.0,
            diesel_times=0.443,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=1.546,  # 1.55
            renewables_fraction=0.322,
            unmet_energy_fraction=0.044,  # 0.045
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_and_storage(self):
        """
        Tests the case with diesel and storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=18.489,  # 18.43
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.006,
            blackouts=0.098,
            cumulative_cost=38854.361,  # 38831.366
            cumulative_ghgs=48260.038,  # 48163.701
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.901,
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=1.534,  # 1.538
            renewables_fraction=0.0,
            unmet_energy_fraction=0.021,
        )

    @pytest.mark.integtest
    def test_self_consumption_diesel_only(self):
        """
        Tests the case with diesel only.

        The test simulation uses no PV or storage.

        """

        info_file_data = self._run_clover_simulation(
            True,
            False,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=18.494,  # 18.435
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.0,
            blackouts=0.099,  # 0.98
            cumulative_cost=27865.705,  # 27843.344
            cumulative_ghgs=44895.028,  # 44845.028  # 44803.006
            cumulative_pv_generation=0.0,
            diesel_capacity=3.0,
            diesel_times=0.901,  # 0.902
            final_pv_size=0.0,
            final_storage_size=0.0,
            initial_pv_size=0.0,
            initial_storage_size=0.0,
            lcue=1.100,  # 1.103
            renewables_fraction=0.0,
            unmet_energy_fraction=0.021,
        )

    @pytest.mark.integtest
    def test_self_consumption_grid_pv_and_storage(self):
        """
        Tests the case with grid, PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=1.903,  # 1.894,  # 5.288
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=9.32,  # 7.516
            blackouts=0.087,  # 0.029
            cumulative_cost=42710.899,  # 43051.376,  # 41618.403
            cumulative_ghgs=88822.543,  # 92127.493,  # 82405.975
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=20.225,  # 21.342
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.737,  # 1.738,  # 1.6
            renewables_fraction=0.888,  # 0.889,  # 0.716
            unmet_energy_fraction=0.098,  # 0.099,  # 0.032
        )

    @pytest.mark.integtest
    def test_self_consumption_grid_and_pv(self):
        """
        Tests the case with grid and PV.

        The test simulation uses:
            - a PV system size of 20 kWP.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=5.303,  # 5.288
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=0.0,
            blackouts=0.302,
            cumulative_cost=43868.825,  # 43868.076
            cumulative_ghgs=192866.325,  # 192838.735
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=1.981,  # 1.985
            renewables_fraction=0.523,
            unmet_energy_fraction=0.412,  # 0.411
        )

    @pytest.mark.integtest
    def test_self_consumption_grid_and_storage(self):
        """
        Tests the case with grid and storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.211,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.006,  # 0.005
            blackouts=0.611,  # 0.610
            cumulative_cost=38567.808,  # 38565.669
            cumulative_ghgs=133939.866,  # 133907.16
            cumulative_pv_generation=0.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=2.496,  # 2.501
            renewables_fraction=0.001,
            unmet_energy_fraction=0.618,
        )

    @pytest.mark.integtest
    def test_self_consumption_grid_only(self):
        """
        Tests the case with only grid.

        The test simulation uses no PV or storage.

        """

        info_file_data = self._run_clover_simulation(
            False,
            True,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=7.212,  # 7.196
            average_daily_grid_times=9.338,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.0,
            blackouts=0.611,
            cumulative_cost=27585.625,  # 27585.402
            cumulative_ghgs=130651.917,  # 130629.73
            cumulative_pv_generation=0.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=0.0,
            final_storage_size=0.0,
            initial_pv_size=0.0,
            initial_storage_size=0.0,
            lcue=1.390,  # 1.393
            renewables_fraction=0.0,
            unmet_energy_fraction=0.618,
        )

    @pytest.mark.integtest
    def test_self_consumption_pv_and_storage(self):
        """
        Tests the case with PV and storage.

        The test simulation uses:
            - a PV system size of 20 kWP;
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            False,
            True,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
            storage_size=25,
        )

        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=9.320,  # 9.807
            blackouts=0.174,  # 0.171
            cumulative_cost=44329.094,  # 44260.245
            cumulative_ghgs=102560.78,  # 101882.52
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=20.225,  # 20.227
            initial_pv_size=20.0,
            initial_storage_size=25.0,
            lcue=1.930,  # 1.87
            renewables_fraction=1.0,
            unmet_energy_fraction=0.199,  # 0.196
        )

    @pytest.mark.integtest
    def test_self_consumption_pv_only(self):
        """
        Tests the case with only PV.

        The test simulation uses:
            - a PV system size of 20 kWP.

        """

        info_file_data = self._run_clover_simulation(
            False,
            False,
            True,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            pv_size=20,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=5.81,  # 5.801
            average_daily_storage_energy=0.0,
            blackouts=0.543,
            cumulative_cost=51804.581,  # 51805.298,
            cumulative_ghgs=254995.885,  # 255001.055
            cumulative_pv_generation=36685.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=19.0,
            final_storage_size=0.0,
            initial_pv_size=20.0,
            initial_storage_size=0.0,
            lcue=3.811,  # 3.816
            renewables_fraction=1.0,
            unmet_energy_fraction=0.692,
        )

    @pytest.mark.integtest
    def test_self_consumption_storage_only(self):
        """
        Tests the case with only storage.

        The test simulation uses:
            - a storage system size of 25 kWh.

        """

        info_file_data = self._run_clover_simulation(
            False,
            False,
            False,
            True,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
            storage_size=25,
        )
        self._check_output(
            info_file_data,
            average_daily_diesel=0.0,
            average_daily_grid_energy=0.0,
            average_daily_grid_times=0.0,
            average_daily_renewables_energy=0.0,
            average_daily_storage_energy=0.006,
            blackouts=0.999,
            cumulative_cost=46513.247,  # 46512.623,
            cumulative_ghgs=193806.71,  # 193802.42
            cumulative_pv_generation=0.0,
            diesel_capacity=0.0,
            diesel_times=0.0,
            final_pv_size=0.0,
            final_storage_size=24.997,
            initial_pv_size=0.0,
            initial_storage_size=25.0,
            lcue=2420.92,  # 2315.347
            renewables_fraction=1.0,
            unmet_energy_fraction=1.0,
        )

    # @unittest.skip("No need to test scenario with no power generation sources.")
    @pytest.mark.integtest
    @pytest.mark.skip("No renewable assets")
    def test_self_consumption_no_diesel_no_grid_no_pv_no_storage(self):
        """
        Tests the case with diesel, grid, PV and storage.

        The test simulation uses no PV or storage.

        """

        _ = self._run_clover_simulation(
            False,
            False,
            False,
            False,
            prioritisation_strategy=PrioritisationStrategy.SELF_CONSUMPTION,
        )
