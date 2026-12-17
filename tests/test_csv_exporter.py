from src.testbench.csv_exporter import CSVExporter
from src.testbench.measurement import Measurement
from src.testbench.sensor import Sensor
import pytest
from pathlib import Path
import csv
from unittest.mock import patch
import builtins

def test_csv_exporter_initialize_and_get_file_path():
    exp = CSVExporter("abc.csv")
    exp1 = CSVExporter("  abc.csv  ")
    assert exp.file_path == Path("abc.csv")
    assert exp1.file_path == Path("abc.csv")

def test_csv_exporter_accepts_path_object(tmp_path):
    file_path = Path(tmp_path/"abc.csv")
    exp = CSVExporter(file_path)
    assert exp.file_path == file_path

@pytest.mark.parametrize("file_path", ["", None, True, "   ", "trr", "trr.html"])
def test_csv_exporter_initialize_with_invalid_file_path(file_path):
    with pytest.raises(ValueError):
        CSVExporter(file_path)

@pytest.mark.parametrize("input", ["", None, True, "   ", "trr", "trr.html", {"a" : "b"}, (1, 2)])
def test_csv_exporter_export_measurements_non_list_inputs(input):
    exp = CSVExporter("abc.csv")
    with pytest.raises(TypeError):
        exp.export_measurements(input)

def test_csv_exporter_export_measurements_invalid_object_inside_list():
    exp = CSVExporter("abc.csv")
    ls = ["a", "b"]
    with pytest.raises(TypeError):
        exp.export_measurements(ls)

def test_csv_exporter_export_measurements_with_empty_list():
    exp = CSVExporter("abc.csv")
    assert exp.export_measurements([]) is None

def test_csv_exporter_creates_csv_file(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    exp.export_measurements([])
    assert exp.file_path.is_file()      

def test_csv_exporter_writes_correct_headers(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    exp.export_measurements([])
    with open(exp.file_path, "r", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)

        assert headers == ["Sensor ID" ,"Sensor Type", "Value", "Unit","Timestamp"], "CSV headers do not match the expected columns"

def test_csv_exporter_writes_measurement_rows(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    meas1 = Measurement(sens1, 24)
    meas2 = Measurement(sens1, 26)
    meas3 = Measurement(sens1, 27)
    meas4 = Measurement(sens1, 25)
    meas5 = Measurement(sens1, 27)
    ls = [meas1, meas2, meas3, meas4, meas5]
    exp.export_measurements(ls)

    expected_list = [
        ["Sensor ID" ,"Sensor Type", "Value", "Unit","Timestamp"],
        ["TEMP-101", "Temperature", str(meas1.value), "Celsius", str(meas1.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas2.value), "Celsius", str(meas2.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas3.value), "Celsius", str(meas3.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas4.value), "Celsius", str(meas4.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas5.value), "Celsius", str(meas5.timestamp.isoformat(timespec="seconds"))],
    ]

    with open(exp.file_path, "r", newline="") as file:
        reader = csv.reader(file)

        for exp_l in expected_list:
            assert exp_l == next(reader)

        with pytest.raises(StopIteration):
            next(reader)


def test_csv_exporter_overwrites_existing_file(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    meas1 = Measurement(sens1, 24)
    meas2 = Measurement(sens1, 26)
    meas3 = Measurement(sens1, 27)
    meas4 = Measurement(sens1, 25)
    meas5 = Measurement(sens1, 27)

    ls1 = [meas1, meas2, meas3, meas4, meas5]
    ls2 = [meas5, meas4, meas3, meas2, meas1]

    exp.export_measurements(ls2)
    exp.export_measurements(ls1)

    expected_list = [
        ["Sensor ID" ,"Sensor Type", "Value", "Unit","Timestamp"],
        ["TEMP-101", "Temperature", str(meas1.value), "Celsius", str(meas1.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas2.value), "Celsius", str(meas2.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas3.value), "Celsius", str(meas3.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas4.value), "Celsius", str(meas4.timestamp.isoformat(timespec="seconds"))],
        ["TEMP-101", "Temperature", str(meas5.value), "Celsius", str(meas5.timestamp.isoformat(timespec="seconds"))],
    ]

    with open(exp.file_path, "r", newline="") as file:
        reader = csv.reader(file)

        for exp_l in expected_list:
            assert exp_l == next(reader)

        with pytest.raises(StopIteration):
                    next(reader)

def test_csv_exporter_raises_file_not_found_error(tmp_path):
    exp = CSVExporter(tmp_path/"folder"/"abc.csv")
    with pytest.raises(FileNotFoundError):
        exp.export_measurements([])

def test_csv_exporter_raises_permission_error(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")

    def mock_open(file, mode, newline):
        raise PermissionError("Does not have permission to write")
    
    with patch.object(builtins, "open", mock_open):
        with pytest.raises(PermissionError):
            exp.export_measurements([])