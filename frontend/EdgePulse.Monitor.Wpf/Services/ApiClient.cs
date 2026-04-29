using System.Globalization;
using System.Net.Http;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using EdgePulse.Monitor.Wpf.Models;

namespace EdgePulse.Monitor.Wpf.Services;

public sealed class ApiClient
{
    private readonly HttpClient _httpClient = new();
    private readonly JsonSerializerOptions _jsonOptions = new(JsonSerializerDefaults.Web);

    public string BaseUrl { get; set; } = "http://localhost:8000/api/v1";

    public async Task<DashboardSummaryDto> GetDashboardSummaryAsync(CancellationToken cancellationToken)
    {
        return await GetJsonAsync<DashboardSummaryDto>("dashboard/summary", cancellationToken);
    }

    public async Task<DeviceSeriesDto> GetDeviceSeriesAsync(string deviceId, CancellationToken cancellationToken)
    {
        return await GetJsonAsync<DeviceSeriesDto>($"dashboard/devices/{Uri.EscapeDataString(deviceId)}/series?limit=80", cancellationToken);
    }

    public async Task<AlertListDto> GetAlertsAsync(bool unacknowledgedOnly, CancellationToken cancellationToken)
    {
        var suffix = unacknowledgedOnly ? "?unacknowledged=true" : "";
        return await GetJsonAsync<AlertListDto>($"alerts{suffix}", cancellationToken);
    }

    public async Task<SensorLogListDto> GetSensorLogsAsync(string? deviceId, CancellationToken cancellationToken)
    {
        var query = new StringBuilder("sensor-logs?page=1&pageSize=100");
        if (!string.IsNullOrWhiteSpace(deviceId))
        {
            query.Append(CultureInfo.InvariantCulture, $"&deviceId={Uri.EscapeDataString(deviceId)}");
        }

        return await GetJsonAsync<SensorLogListDto>(query.ToString(), cancellationToken);
    }

    public async Task<DeviceSettingDto> GetDeviceSettingAsync(string deviceId, CancellationToken cancellationToken)
    {
        return await GetJsonAsync<DeviceSettingDto>($"settings/devices/{Uri.EscapeDataString(deviceId)}", cancellationToken);
    }

    public async Task<DeviceSettingDto> SaveDeviceSettingAsync(DeviceSettingDto setting, CancellationToken cancellationToken)
    {
        var response = await _httpClient.PutAsJsonAsync(BuildUri($"settings/devices/{Uri.EscapeDataString(setting.DeviceId)}"), setting, _jsonOptions, cancellationToken);
        response.EnsureSuccessStatusCode();
        return (await response.Content.ReadFromJsonAsync<DeviceSettingDto>(_jsonOptions, cancellationToken))!;
    }

    public async Task AcknowledgeAlertAsync(int alertId, CancellationToken cancellationToken)
    {
        var response = await _httpClient.PostAsJsonAsync(BuildUri($"alerts/{alertId}/ack"), new AlertAckRequest(), _jsonOptions, cancellationToken);
        response.EnsureSuccessStatusCode();
    }

    public async Task TestConnectionAsync(CancellationToken cancellationToken)
    {
        using var response = await _httpClient.GetAsync(BuildUri("dashboard/summary"), cancellationToken);
        response.EnsureSuccessStatusCode();
    }

    private async Task<T> GetJsonAsync<T>(string relativePath, CancellationToken cancellationToken)
    {
        var result = await _httpClient.GetFromJsonAsync<T>(BuildUri(relativePath), _jsonOptions, cancellationToken);
        return result ?? throw new InvalidOperationException("The API returned an empty response.");
    }

    private Uri BuildUri(string relativePath)
    {
        return new Uri($"{BaseUrl.TrimEnd('/')}/{relativePath.TrimStart('/')}");
    }
}
