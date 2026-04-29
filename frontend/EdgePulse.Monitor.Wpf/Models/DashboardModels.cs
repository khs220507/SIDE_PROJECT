using System.Text.Json.Serialization;

namespace EdgePulse.Monitor.Wpf.Models;

public sealed class DashboardSummaryDto
{
    public int TotalDevices { get; set; }
    public int NormalCount { get; set; }
    public int WarningCount { get; set; }
    public int CriticalCount { get; set; }
    public int OfflineCount { get; set; }
    public int UnacknowledgedAlerts { get; set; }
    public DateTime? LatestUpdatedAt { get; set; }
    public List<DashboardDeviceDto> Devices { get; set; } = [];
}

public sealed class DashboardDeviceDto
{
    public string DeviceId { get; set; } = "";
    public string Name { get; set; } = "";
    public string Status { get; set; } = "";
    public double? Temperature { get; set; }
    public double? Vibration { get; set; }
    public double? CurrentAmp { get; set; }
    public int? Rpm { get; set; }
}

public sealed class DeviceSeriesDto
{
    public string DeviceId { get; set; } = "";
    public List<DeviceSeriesPointDto> Items { get; set; } = [];
}

public sealed class DeviceSeriesPointDto
{
    public DateTime MeasuredAt { get; set; }
    public double Temperature { get; set; }
    public double Vibration { get; set; }
    public double CurrentAmp { get; set; }
    public int Rpm { get; set; }
    public string Status { get; set; } = "";
}

public sealed class AlertDto
{
    public int Id { get; set; }
    public string DeviceId { get; set; } = "";
    public string Level { get; set; } = "";
    public string Type { get; set; } = "";
    public string Message { get; set; } = "";
    public bool IsAcknowledged { get; set; }
    public DateTime OccurredAt { get; set; }
    public DateTime? AcknowledgedAt { get; set; }
}

public sealed class AlertListDto
{
    public List<AlertDto> Items { get; set; } = [];
}

public sealed class SensorLogDto
{
    public long Id { get; set; }
    public string DeviceId { get; set; } = "";
    public double Temperature { get; set; }
    public double Vibration { get; set; }
    public double CurrentAmp { get; set; }
    public int Rpm { get; set; }
    public string Status { get; set; } = "";
    public DateTime MeasuredAt { get; set; }
}

public sealed class SensorLogListDto
{
    public int Page { get; set; }
    public int PageSize { get; set; }
    public int TotalCount { get; set; }
    public List<SensorLogDto> Items { get; set; } = [];
}

public sealed class DeviceSettingDto
{
    public string DeviceId { get; set; } = "";
    public double TemperatureWarning { get; set; }
    public double TemperatureCritical { get; set; }
    public double VibrationWarning { get; set; }
    public double VibrationCritical { get; set; }
    public int OfflineSeconds { get; set; }
}

public sealed class AlertAckRequest
{
    [JsonPropertyName("userId")]
    public string? UserId { get; set; }
}
