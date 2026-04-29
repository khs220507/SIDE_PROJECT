using System.Collections.ObjectModel;
using System.Windows.Input;
using System.Windows.Threading;
using EdgePulse.Monitor.Wpf.Commands;
using EdgePulse.Monitor.Wpf.Models;
using EdgePulse.Monitor.Wpf.Services;

namespace EdgePulse.Monitor.Wpf.ViewModels;

public sealed class MainWindowViewModel : ViewModelBase
{
    private readonly ApiClient _apiClient = new();
    private readonly DispatcherTimer _refreshTimer;
    private DashboardSummaryDto _summary = new();
    private DashboardDeviceDto? _selectedDevice;
    private DeviceSettingDto _selectedSetting = new();
    private bool _isBusy;
    private bool _useSampleData;
    private string _apiBaseUrl = "http://localhost:8000/api/v1";
    private string _connectionStatus = "Waiting";
    private DateTime? _lastRefreshAt;

    public MainWindowViewModel()
    {
        RefreshCommand = new RelayCommand(async () => await RefreshAsync());
        TestConnectionCommand = new RelayCommand(async () => await TestConnectionAsync());
        SaveSettingCommand = new RelayCommand(async () => await SaveSettingAsync(), () => SelectedDevice is not null);
        AcknowledgeAlertCommand = new RelayCommand(async parameter => await AcknowledgeAlertAsync(parameter as AlertDto));
        SelectDeviceCommand = new RelayCommand(async parameter => await SelectDeviceAsync(parameter as DashboardDeviceDto));

        _refreshTimer = new DispatcherTimer { Interval = TimeSpan.FromSeconds(5) };
        _refreshTimer.Tick += async (_, _) => await RefreshAsync();
        _refreshTimer.Start();

        _ = RefreshAsync();
    }

    public DashboardSummaryDto Summary
    {
        get => _summary;
        private set => SetProperty(ref _summary, value);
    }

    public ObservableCollection<DashboardDeviceDto> Devices { get; } = [];

    public ObservableCollection<AlertDto> Alerts { get; } = [];

    public ObservableCollection<SensorLogDto> Logs { get; } = [];

    public ObservableCollection<DeviceSeriesPointDto> Series { get; } = [];

    public DashboardDeviceDto? SelectedDevice
    {
        get => _selectedDevice;
        set
        {
            if (SetProperty(ref _selectedDevice, value))
            {
                _ = LoadDeviceDetailsAsync();
            }
        }
    }

    public DeviceSettingDto SelectedSetting
    {
        get => _selectedSetting;
        set => SetProperty(ref _selectedSetting, value);
    }

    public IReadOnlyList<double> TemperatureSeries => Series.Select(point => point.Temperature).ToList();

    public IReadOnlyList<double> VibrationSeries => Series.Select(point => point.Vibration).ToList();

    public IReadOnlyList<double> CurrentSeries => Series.Select(point => point.CurrentAmp).ToList();

    public bool IsBusy
    {
        get => _isBusy;
        set => SetProperty(ref _isBusy, value);
    }

    public bool UseSampleData
    {
        get => _useSampleData;
        set => SetProperty(ref _useSampleData, value);
    }

    public string ApiBaseUrl
    {
        get => _apiBaseUrl;
        set
        {
            if (SetProperty(ref _apiBaseUrl, value))
            {
                _apiClient.BaseUrl = value;
            }
        }
    }

    public string ConnectionStatus
    {
        get => _connectionStatus;
        private set => SetProperty(ref _connectionStatus, value);
    }

    public DateTime? LastRefreshAt
    {
        get => _lastRefreshAt;
        private set => SetProperty(ref _lastRefreshAt, value);
    }

    public ICommand RefreshCommand { get; }

    public ICommand TestConnectionCommand { get; }

    public ICommand SaveSettingCommand { get; }

    public ICommand AcknowledgeAlertCommand { get; }

    public ICommand SelectDeviceCommand { get; }

    private async Task RefreshAsync()
    {
        if (IsBusy)
        {
            return;
        }

        IsBusy = true;
        try
        {
            var summary = UseSampleData ? SampleDataFactory.CreateSummary() : await _apiClient.GetDashboardSummaryAsync(CancellationToken.None);
            ApplySummary(summary);

            var alerts = UseSampleData ? SampleDataFactory.CreateAlerts() : await _apiClient.GetAlertsAsync(unacknowledgedOnly: false, CancellationToken.None);
            Replace(Alerts, alerts.Items);

            if (SelectedDevice is null && Devices.Count > 0)
            {
                SelectedDevice = Devices[0];
            }
            else
            {
                await LoadDeviceDetailsAsync();
            }

            LastRefreshAt = DateTime.Now;
            ConnectionStatus = UseSampleData ? "Sample data" : "Connected";
        }
        catch (Exception ex)
        {
            UseSampleData = true;
            ConnectionStatus = $"API unavailable: {ex.Message}";
            ApplySummary(SampleDataFactory.CreateSummary());
            Replace(Alerts, SampleDataFactory.CreateAlerts().Items);
            SelectedDevice ??= Devices.FirstOrDefault();
            await LoadDeviceDetailsAsync();
            LastRefreshAt = DateTime.Now;
        }
        finally
        {
            IsBusy = false;
        }
    }

    private async Task LoadDeviceDetailsAsync()
    {
        if (SelectedDevice is null)
        {
            return;
        }

        if (UseSampleData)
        {
            Replace(Series, SampleDataFactory.CreateSeries(SelectedDevice.DeviceId).Items);
            Replace(Logs, SampleDataFactory.CreateLogs(SelectedDevice.DeviceId).Items);
            SelectedSetting = SampleDataFactory.CreateSetting(SelectedDevice.DeviceId);
            NotifySeriesChanged();
            return;
        }

        try
        {
            var series = await _apiClient.GetDeviceSeriesAsync(SelectedDevice.DeviceId, CancellationToken.None);
            Replace(Series, series.Items);

            var logs = await _apiClient.GetSensorLogsAsync(SelectedDevice.DeviceId, CancellationToken.None);
            Replace(Logs, logs.Items);
        }
        catch (Exception ex)
        {
            ConnectionStatus = $"Device detail fallback: {ex.Message}";
            Replace(Series, SampleDataFactory.CreateSeries(SelectedDevice.DeviceId).Items);
            Replace(Logs, SampleDataFactory.CreateLogs(SelectedDevice.DeviceId).Items);
        }

        try
        {
            SelectedSetting = await _apiClient.GetDeviceSettingAsync(SelectedDevice.DeviceId, CancellationToken.None);
        }
        catch
        {
            SelectedSetting = SampleDataFactory.CreateSetting(SelectedDevice.DeviceId);
        }

        NotifySeriesChanged();
    }

    private async Task TestConnectionAsync()
    {
        try
        {
            _apiClient.BaseUrl = ApiBaseUrl;
            await _apiClient.TestConnectionAsync(CancellationToken.None);
            UseSampleData = false;
            ConnectionStatus = "Connected";
            await RefreshAsync();
        }
        catch (Exception ex)
        {
            ConnectionStatus = $"Connection failed: {ex.Message}";
        }
    }

    private async Task SaveSettingAsync()
    {
        if (SelectedDevice is null || UseSampleData)
        {
            ConnectionStatus = UseSampleData ? "Settings are preview-only in sample mode." : "Select a device first.";
            return;
        }

        SelectedSetting.DeviceId = SelectedDevice.DeviceId;
        SelectedSetting = await _apiClient.SaveDeviceSettingAsync(SelectedSetting, CancellationToken.None);
        ConnectionStatus = "Settings saved";
    }

    private async Task AcknowledgeAlertAsync(AlertDto? alert)
    {
        if (alert is null)
        {
            return;
        }

        if (!UseSampleData)
        {
            await _apiClient.AcknowledgeAlertAsync(alert.Id, CancellationToken.None);
        }

        alert.IsAcknowledged = true;
        await RefreshAsync();
    }

    private async Task SelectDeviceAsync(DashboardDeviceDto? device)
    {
        if (device is not null)
        {
            SelectedDevice = device;
            await LoadDeviceDetailsAsync();
        }
    }

    private void ApplySummary(DashboardSummaryDto summary)
    {
        Summary = summary;
        Replace(Devices, summary.Devices);
    }

    private static void Replace<T>(ObservableCollection<T> collection, IEnumerable<T> items)
    {
        collection.Clear();
        foreach (var item in items)
        {
            collection.Add(item);
        }
    }

    private void NotifySeriesChanged()
    {
        OnPropertyChanged(nameof(TemperatureSeries));
        OnPropertyChanged(nameof(VibrationSeries));
        OnPropertyChanged(nameof(CurrentSeries));
    }
}
