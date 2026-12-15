EESchema Schematic File Version 4
LIBS:target-cache
EELAYER 29 0
EELAYER END
$Descr A4 11693 8268
encoding utf-8
Sheet 1 1
Title "ESP32-S3-WROOM-1-N8 application interface test fixture"
$EndDescr
$Comp
L ESP32-S3-WROOM-1-N8 U1
U 1 1 60000001
P 3500 3000
F 0 "U1" H 3500 2450 50  0000 C CNN
F 1 "ESP32-S3-WROOM-1-N8" H 3500 2550 50  0000 C CNN
	1    3500 3000
	1    0    0    -1
$EndComp
$Comp
L PORT7 J1
U 1 1 60000002
P 6500 3000
F 0 "J1" H 6500 2450 50  0000 C CNN
F 1 "PORT7" H 6500 2550 50  0000 C CNN
	1    6500 3000
	1    0    0    -1
$EndComp
Wire Wire Line
	4300 2700 5700 2700
Text Label 4300 2700 0    50   ~ 0
DBG_TX
Wire Wire Line
	4300 2800 5700 2800
Text Label 4300 2800 0    50   ~ 0
DBG_RX
Wire Wire Line
	4300 2900 5700 2900
Text Label 4300 2900 0    50   ~ 0
KEY1
Wire Wire Line
	4300 3000 5700 3000
Text Label 4300 3000 0    50   ~ 0
KEY2
Wire Wire Line
	4300 3100 5700 3100
Text Label 4300 3100 0    50   ~ 0
LED_EN
Wire Wire Line
	4300 3200 5700 3200
Text Label 4300 3200 0    50   ~ 0
PWM_A
Wire Wire Line
	4300 3300 5700 3300
Text Label 4300 3300 0    50   ~ 0
PWM_B
$EndSCHEMATC
