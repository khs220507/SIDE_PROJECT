using System.Globalization;
using System.Windows.Data;
using System.Windows.Media;

namespace EdgePulse.Monitor.Wpf.Converters;

public sealed class StatusBrushConverter : IValueConverter
{
    public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
    {
        return (value?.ToString()?.ToUpperInvariant()) switch
        {
            "NORMAL" => new SolidColorBrush(Color.FromRgb(15, 118, 110)),
            "WARNING" => new SolidColorBrush(Color.FromRgb(183, 121, 31)),
            "CRITICAL" => new SolidColorBrush(Color.FromRgb(185, 28, 28)),
            "OFFLINE" => new SolidColorBrush(Color.FromRgb(82, 96, 109)),
            _ => new SolidColorBrush(Color.FromRgb(101, 115, 134))
        };
    }

    public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
    {
        throw new NotSupportedException();
    }
}
