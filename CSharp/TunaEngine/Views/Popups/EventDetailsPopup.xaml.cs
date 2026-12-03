using Microsoft.Maui.Controls.Shapes;
using System.Text.Json;
using TunaEngine.Services;
using TunaEngine.State;
using TunaEngine.Views;

namespace TunaEngine.Views.Popups;

public sealed class EventDetailsPopup : ContentView
{
    private readonly TaskCompletionSource<bool> _completion =
        new(TaskCreationOptions.RunContinuationsAsynchronously);
    private readonly StateButton _participationButton;
    private readonly TunaEngineApiClient _apiClient;
    private readonly Entry _pickupEntry;
    private readonly Entry _seatsEntry;
    private readonly Entry _departureEntry;
    private readonly Label _transportError;
    private StateButton _passengerButton = null!;
    private StateButton _submitRideButton = null!;
    private readonly VerticalStackLayout _rideFields = new() { Spacing = 8 };
    private View _transportSection = null!;
    private readonly ApiEvent _event;

    public Task<bool> Completion => _completion.Task;

    public EventDetailsPopup(
        ApiEvent item,
        TunaEngineApiClient apiClient)
    {
        _event = item;
        _apiClient = apiClient;
        var close = new StateButton
        {
            Text = "Fechar",
            TextColor = ViewTheme.Text,
            BackgroundColor = ViewTheme.SurfaceDark,
            CornerRadius = 10
        };
        close.Clicked += (_, _) => Cancel();
        var participating = IsParticipating(item);
        _participationButton = new StateButton
        {
            Text = participating ? "Não participo" : "Participo",
            TextColor = Colors.White,
            BackgroundColor = participating ? ViewTheme.Danger : ViewTheme.Accent,
            CornerRadius = 10
        };
        ViewTheme.BindAction(_participationButton, ToggleParticipation);
        _pickupEntry = new Entry
        {
            Placeholder = "Local de recolha",
            TextColor = ViewTheme.Text,
            PlaceholderColor = ViewTheme.Muted,
            BackgroundColor = ViewTheme.SurfaceDark
        };
        _seatsEntry = new Entry
        {
            Placeholder = "Lugares disponíveis",
            Text = "1",
            Keyboard = Keyboard.Numeric,
            TextColor = ViewTheme.Text,
            PlaceholderColor = ViewTheme.Muted,
            BackgroundColor = ViewTheme.SurfaceDark
        };
        _departureEntry = new Entry
        {
            Placeholder = "Hora de partida (HH:mm)",
            TextColor = ViewTheme.Text,
            PlaceholderColor = ViewTheme.Muted,
            BackgroundColor = ViewTheme.SurfaceDark
        };
        _transportError = new Label
        {
            IsVisible = false,
            TextColor = ViewTheme.Error,
            FontSize = 13
        };

        var content = new VerticalStackLayout { Spacing = 12 };
        content.Children.Add(ViewTheme.TextLabel(item.Name, 23, true));
        content.Children.Add(ViewTheme.TextLabel(
            $"{item.Date.ToLocalTime():dd/MM/yyyy HH:mm} · {item.Location}",
            14,
            color: ViewTheme.Muted));
        content.Children.Add(Section(
            "Boleias",
            item.Boleias.Count == 0
                ? ["Nenhuma boleia registada."]
                : item.Boleias.Select(ride =>
                    $"{FindMember(ride.DriverId)} · {ride.PickupLocation} · " +
                    $"{ride.DepartureHour} · {ride.AvailableSeats - ride.PassengerIds.Count} lugares disponíveis").ToList()));
        if (AppSession.IsDirection)
        {
            content.Children.Add(Section("Participantes", item.Participants.Count == 0
                ? ["Nenhum participante registado."]
                : item.Participants.Select(participant =>
                    $"{FindMember(participant.MemberId)} · {participant.AttendanceStatus}").ToList()));
            content.Children.Add(Section("Instrumentos", item.Instruments_Needed.Count == 0
                ? ["Nenhum instrumento registado."]
                : item.Instruments_Needed.Select(instrument =>
                    $"{instrument.Designation} · quantidade: {instrument.Quantity}").ToList()));
        }
        content.Children.Add(_participationButton);
        _transportSection = BuildTransportSection();
        _transportSection.IsVisible = participating;
        content.Children.Add(_transportSection);
        content.Children.Add(close);

        Content = new Border
        {
            WidthRequest = 500,
            MaximumWidthRequest = 680,
            Padding = 22,
            BackgroundColor = ViewTheme.Surface,
            Stroke = ViewTheme.Stroke,
            StrokeThickness = 1,
            StrokeShape = new RoundRectangle { CornerRadius = 12 },
            Content = new ScrollView { MaximumHeightRequest = 700, Content = content }
        };
    }

    private View BuildTransportSection()
    {
        var direct = new StateButton
        {
            Text = "Vou direto",
            TextColor = Colors.White,
            BackgroundColor = ViewTheme.SurfaceDark,
            CornerRadius = 10
        };
        direct.Clicked += async (_, _) => await ChooseDirectTravel();

        var offer = new StateButton
        {
            Text = "Dou boleia",
            TextColor = Colors.White,
            BackgroundColor = ViewTheme.SurfaceDark,
            CornerRadius = 10
        };
        offer.Clicked += (_, _) =>
        {
            _rideFields.IsVisible = true;
            _submitRideButton.IsVisible = true;
            _transportError.IsVisible = false;
        };

        _submitRideButton = new StateButton
        {
            Text = "Submeter boleia",
            TextColor = Colors.White,
            BackgroundColor = ViewTheme.Accent,
            CornerRadius = 10,
            IsVisible = false
        };
        _submitRideButton.Clicked += async (_, _) => await OfferRide();

        var rideRequested = _event.RideRequestMemberIds.Any(memberId =>
            string.Equals(memberId, AppSession.ProfileMemberId, StringComparison.OrdinalIgnoreCase));
        _passengerButton = new StateButton
        {
            Text = rideRequested ? "Cancelar pedido de boleia" : "Preciso de boleia",
            TextColor = Colors.White,
            BackgroundColor = ViewTheme.SurfaceDark,
            CornerRadius = 10
        };
        _passengerButton.Clicked += async (_, _) => await JoinRide();
        _rideFields.Children.Add(_pickupEntry);
        _rideFields.Children.Add(_seatsEntry);
        _rideFields.Children.Add(_departureEntry);
        _rideFields.Children.Add(_submitRideButton);
        _rideFields.IsVisible = false;

        return Section("Transporte", new List<string>
        {
            "Escolha uma opção de transporte."
        }, new VerticalStackLayout
        {
            Spacing = 8,
            Children =
            {
                direct,
                _passengerButton,
                offer,
                _rideFields,
                _transportError
            }
        });
    }

    private async Task OfferRide()
    {
        if (string.IsNullOrWhiteSpace(AppSession.ProfileMemberId) ||
            string.IsNullOrWhiteSpace(_pickupEntry.Text) ||
            string.IsNullOrWhiteSpace(_departureEntry.Text) ||
            !int.TryParse(_seatsEntry.Text, out var seats) || seats <= 0)
        {
            ShowTransportError("Indique o local, a hora de partida e um número de lugares válido.");
            return;
        }

        if (!TryParseDepartureHour(_departureEntry.Text, out var departureHour))
        {
            ShowTransportError("Indique a hora no formato HH:mm.");
            return;
        }

        if (await UpdateTransportAsync(new TransportChoice(
                TransportAction.OfferRide,
                _pickupEntry.Text.Trim(),
                seats,
                null,
                departureHour)))
        {
            _pickupEntry.Text = "";
            _departureEntry.Text = "";
        }
    }

    private async Task JoinRide()
    {
        if (await UpdateTransportAsync(new TransportChoice(
                TransportAction.RequestRide,
                "",
                0,
                null,
                null)))
        {
            var requested = _event.RideRequestMemberIds.Any(memberId =>
                string.Equals(memberId, AppSession.ProfileMemberId, StringComparison.OrdinalIgnoreCase));
            _passengerButton.Text = requested
                ? "Cancelar pedido de boleia"
                : "Preciso de boleia";
            ShowTransportError(requested
                ? "Pedido de boleia registado."
                : "Pedido de boleia cancelado.");
        }
    }

    private async Task ChooseDirectTravel()
    {
        if (await UpdateTransportAsync(new TransportChoice(
                TransportAction.GoDirect,
                "",
                0,
                null,
                null)))
        {
            ShowTransportError("Confirmado: vai direto ao evento.");
        }
    }

    private void ShowTransportError(string message)
    {
        _transportError.Text = message;
        _transportError.IsVisible = true;
    }

    private static bool TryParseDepartureHour(string? value, out string departureHour)
    {
        departureHour = value?.Trim() ?? "";
        return TimeSpan.TryParse(departureHour, out var time) &&
               time >= TimeSpan.Zero &&
               time < TimeSpan.FromHours(24) &&
               !departureHour.Contains('.');
    }

    private async Task<bool> ToggleParticipationAsync()
    {
        if (string.IsNullOrWhiteSpace(AppSession.ProfileMemberId))
        {
            ShowTransportError("Não foi possível identificar o membro autenticado.");
            return false;
        }

        var wasParticipating = IsParticipating(_event);
        var participants = _event.Participants
            .Where(participant => !string.Equals(
                participant.MemberId,
                AppSession.ProfileMemberId,
                StringComparison.OrdinalIgnoreCase))
            .ToList();

        if (!wasParticipating)
        {
            participants.Add(new ApiEventParticipant
            {
                MemberId = AppSession.ProfileMemberId,
                AttendanceStatus = "pending"
            });
        }

        try
        {
            await SaveEventAsync(participants, _event.Boleias);
            _event.Participants = participants;
            return !wasParticipating;
        }
        catch (Exception exception) when (
            exception is HttpRequestException or JsonException or TaskCanceledException or InvalidOperationException)
        {
            ShowTransportError($"Não foi possível atualizar a participação: {exception.Message}");
            return wasParticipating;
        }
    }

    private async Task<bool> UpdateTransportAsync(TransportChoice choice)
    {
        if (string.IsNullOrWhiteSpace(AppSession.ProfileMemberId))
        {
            ShowTransportError("Não foi possível identificar o membro autenticado.");
            return false;
        }

        var memberId = AppSession.ProfileMemberId;
        var rides = _event.Boleias.ToList();
        var rideRequests = _event.RideRequestMemberIds
            .Where(id => !string.IsNullOrWhiteSpace(id))
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .ToList();
        var directTravel = _event.DirectTravelMemberIds
            .Where(id => !string.IsNullOrWhiteSpace(id))
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .ToList();

        if (choice.Action == TransportAction.OfferRide)
        {
            rides.Add(new ApiEventRide
            {
                DriverId = memberId,
                PickupLocation = choice.PickupLocation,
                DepartureHour = choice.DepartureHour ?? "",
                AvailableSeats = choice.AvailableSeats,
                PassengerIds = []
            });
            rideRequests.RemoveAll(id =>
                string.Equals(id, memberId, StringComparison.OrdinalIgnoreCase));
            directTravel.RemoveAll(id =>
                string.Equals(id, memberId, StringComparison.OrdinalIgnoreCase));
        }
        else if (choice.Action == TransportAction.RequestRide)
        {
            if (rideRequests.Contains(memberId, StringComparer.OrdinalIgnoreCase))
            {
                rideRequests.RemoveAll(id =>
                    string.Equals(id, memberId, StringComparison.OrdinalIgnoreCase));
            }
            else
            {
                rideRequests.Add(memberId);
                directTravel.RemoveAll(id =>
                    string.Equals(id, memberId, StringComparison.OrdinalIgnoreCase));
            }
        }
        else if (choice.Action == TransportAction.GoDirect)
        {
            if (directTravel.Contains(memberId, StringComparer.OrdinalIgnoreCase))
            {
                directTravel.RemoveAll(id =>
                    string.Equals(id, memberId, StringComparison.OrdinalIgnoreCase));
            }
            else
            {
                directTravel.Add(memberId);
                rideRequests.RemoveAll(id =>
                    string.Equals(id, memberId, StringComparison.OrdinalIgnoreCase));
            }
        }

        try
        {
            await SaveEventAsync(
                _event.Participants,
                rides,
                rideRequests,
                directTravel);
            _event.Boleias = rides;
            _event.RideRequestMemberIds = rideRequests;
            _event.DirectTravelMemberIds = directTravel;
            return true;
        }
        catch (Exception exception) when (
            exception is HttpRequestException or JsonException or TaskCanceledException or InvalidOperationException)
        {
            ShowTransportError($"Não foi possível atualizar a boleia: {exception.Message}");
            return false;
        }
    }

    private async Task SaveEventAsync(
        List<ApiEventParticipant> participants,
        List<ApiEventRide> rides,
        List<string>? rideRequests = null,
        List<string>? directTravel = null)
    {
        await _apiClient.PutAsync($"api/events/{_event.Id}", new ApiEventRequest
        {
            EventCode = _event.EventCode ?? "",
            Name = _event.Name,
            Location = _event.Location,
            Date = new DateTimeOffset(_event.Date),
            Participants = participants,
            Instruments_Needed = _event.Instruments_Needed,
            Boleias = rides,
            RideRequestMemberIds = rideRequests ?? _event.RideRequestMemberIds,
            DirectTravelMemberIds = directTravel ?? _event.DirectTravelMemberIds
        });
    }

    private async Task ToggleParticipation()
    {
        var participating = await ToggleParticipationAsync();
        _participationButton.Text = participating ? "Não participo" : "Participo";
        _participationButton.BackgroundColor = participating ? ViewTheme.Danger : ViewTheme.Accent;
        _transportSection.IsVisible = participating;
    }

    private static bool IsParticipating(ApiEvent item) =>
        !string.IsNullOrWhiteSpace(AppSession.ProfileMemberId) &&
        item.Participants.Any(participant =>
            string.Equals(
                participant.MemberId,
                AppSession.ProfileMemberId,
                StringComparison.OrdinalIgnoreCase));

    private static Border Section(string title, List<string> values, View? extra = null)
    {
        var stack = new VerticalStackLayout
        {
            Spacing = 5
        };
        stack.Children.Add(ViewTheme.TextLabel(title, 15, true));
        foreach (var value in values)
        {
            stack.Children.Add(ViewTheme.TextLabel(value, 13, color: ViewTheme.Muted));
        }
        if (extra is not null)
        {
            stack.Children.Add(extra);
        }

        return new Border
        {
            Padding = 12,
            BackgroundColor = ViewTheme.SurfaceDark,
            Stroke = ViewTheme.Stroke,
            StrokeThickness = 1,
            StrokeShape = new RoundRectangle { CornerRadius = 8 },
            Content = stack
        };
    }

    private static string FindMember(string id) =>
        AppSession.Members.FirstOrDefault(member => member.Id == id)?.Name ?? id;

    public void Cancel() =>
        MainThread.BeginInvokeOnMainThread(() => _completion.TrySetResult(true));
}

public enum TransportAction
{
    OfferRide,
    RequestRide,
    GoDirect
}

public sealed record TransportChoice(
    TransportAction Action,
    string PickupLocation,
    int AvailableSeats,
    int? RideIndex,
    string? DepartureHour);
