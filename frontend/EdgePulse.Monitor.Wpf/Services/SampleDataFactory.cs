using EdgePulse.Monitor.Wpf.Models;

namespace EdgePulse.Monitor.Wpf.Services;

public static class SampleDataFactory
{
    private static readonly string[] Statuses = ["NORMAL", "WARNING", "CRITICAL", "OFFLINE"];

    public static DashboardSummaryDto CreateSummary()
    {
        var devices = Enumerable.Range(1, 12)
            .Select(index =>
            {
                var status = Statuses[index % Statuses.Length];
                return new DashboardDeviceDto
                {
                    DeviceId = $"demo-device-{index:00}",
                    Name = $"Press Machine {index:00}",
                    Status = status,
                    Temperature = status == "OFFLINE" ? null : 58 + index * 1.9,
                    Vibration = status == "OFFLINE" ? null : 1.1 + index * 0.18,
                    CurrentAmp = status == "OFFLINE" ? null : 14 + index * 0.7,
                    Rpm = status == "OFFLINE" ? null : 1320 + index * 12
                };
            })
            .ToList();

        return new DashboardSummaryDto
        {
            TotalDevices = devices.Count,
            NormalCount = devices.Count(d => d.Status == "NORMAL"),
            WarningCount = devices.Count(d => d.Status == "WARNING"),
            CriticalCount = devices.Count(d => d.Status == "CRITICAL"),
            OfflineCount = devices.Count(d => d.Status == "OFFLINE"),
            UnacknowledgedAlerts = 4,
            LatestUpdatedAt = DateTime.Now,
            Devices = devices
        };
    }

    public static DeviceSeriesDto CreateSeries(string deviceId)
    {
        var now = DateTime.Now;
        var points = Enumerable.Range(0, 48)
            .Select(i => new DeviceSeriesPointDto
            {
                MeasuredAt = now.AddMinutes((i - 47) * 2),
                Temperature = 63 + Math.Sin(i / 5d) * 6 + i * 0.08,
                Vibration = 1.8 + Math.Cos(i / 6d) * 0.5 + i * 0.01,
                CurrentAmp = 16 + Math.Sin(i / 7d) * 2,
                Rpm = 1400 + (int)(Math.Cos(i / 4d) * 60),
                Status = i > 38 ? "WARNING" : "NORMAL"
            })
            .ToList();

        return new DeviceSeriesDto { DeviceId = deviceId, Items = points };
    }

    public static AlertListDto CreateAlerts()
    {
        return new AlertListDto
        {
            Items =
            [
                new AlertDto { Id = 381, DeviceId = "demo-device-03", Level = "CRITICAL", Type = "TEMPERATURE_HIGH", Message = "Temperature exceeded critical threshold.", OccurredAt = DateTime.Now.AddMinutes(-7) },
                new AlertDto { Id = 379, DeviceId = "demo-device-07", Level = "WARNING", Type = "VIBRATION_HIGH", Message = "Vibration trend is above warning threshold.", OccurredAt = DateTime.Now.AddMinutes(-21) },
                new AlertDto { Id = 376, DeviceId = "demo-device-11", Level = "WARNING", Type = "DEVICE_OFFLINE", Message = "Device heartbeat has stopped.", OccurredAt = DateTime.Now.AddMinutes(-45), IsAcknowledged = true, AcknowledgedAt = DateTime.Now.AddMinutes(-30) }
            ]
        };
    }

    public static SensorLogListDto CreateLogs(string deviceId)
    {
        var series = CreateSeries(deviceId);
        return new SensorLogListDto
        {
            Page = 1,
            PageSize = 100,
            TotalCount = series.Items.Count,
            Items = series.Items
                .OrderByDescending(point => point.MeasuredAt)
                .Select((point, index) => new SensorLogDto
                {
                    Id = 10521 - index,
                    DeviceId = deviceId,
                    Temperature = point.Temperature,
                    Vibration = point.Vibration,
                    CurrentAmp = point.CurrentAmp,
                    Rpm = point.Rpm,
                    Status = point.Status,
                    MeasuredAt = point.MeasuredAt
                })
                .ToList()
        };
    }

    public static DeviceSettingDto CreateSetting(string deviceId)
    {
        return new DeviceSettingDto
        {
            DeviceId = deviceId,
            TemperatureWarning = 70,
            TemperatureCritical = 82,
            VibrationWarning = 2.6,
            VibrationCritical = 3.4,
            OfflineSeconds = 20
        };
    }
}
