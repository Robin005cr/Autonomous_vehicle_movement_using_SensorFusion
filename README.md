# Autonomous_vehicle_movement_using_SensorFusion

## RINEX to CSV

Convert a RINEX 3 navigation file to CSV with Python:

```powershell
python rnxTocsvParser.py --input data\GNSS_RAW_DATA\BRDM00DLR_S_20203010000_01D_MN.rnx
```

The default output is written beside the input with a `.csv` extension. An explicit relative output name is also written beside the input:

```powershell
python rnxTocsvParser.py --input demoName.rnx --output outputName.csv
```

## IMU text to CSV

Convert the whitespace-separated IMU text data to CSV:

```powershell
python txtTocsvParser.py --input data\IMU\MEMS_imu_data.txt
```

The output is written beside the input as `MEMS_imu_data.csv`. Use `--output` to provide a different filename.

## Plot IMU data

Create an interactive Plotly HTML plot from the converted CSV:

```powershell
python visualization\plot_imu_data.py --input data\IMU\MEMS_imu_data.csv
```

The default output is `data\IMU\MEMS_imu_data.html`. Add `--show` to open the plot automatically in a browser.