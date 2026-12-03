using TunaEngine.InventoryService.Models;
using TunaEngine.DocumentsService.Models;
using TunaEngine.EventsService.Models;
using TunaEngine.MembersService.Models;
using Xunit;

public class RequestTests
{
    [Fact]
    public void InventoryRejectsNegativePrice() =>
        Assert.Contains("Price", new InventoryItemRequest { Designation = "Viola", Price = -1 }.GetValidationErrors());

    [Fact]
    public void InventoryPreservesDateAndTrimsDesignation()
    {
        var date = new DateTime(2026, 11, 26, 19, 0, 0, DateTimeKind.Utc);
        var item = new InventoryItemRequest { Designation = " Viola " }.ToDocument("id", "INV-001", date);
        Assert.Equal("Viola", item.Designation);
        Assert.Equal(date, item.DateAdded);
    }

    [Fact]
    public void DocumentTypeRequiresCodeAndLabel() =>
        Assert.Equal(2, new DocumentTypeRequest().GetValidationErrors().Count);

    [Fact]
    public void EventsRequireLocation() =>
        Assert.Contains("Location", new EventsRequest { Name = "Ensaio", Date_Hour = DateTimeOffset.UtcNow }.GetValidationErrors());

    [Fact]
    public void LoginRequiresPassword() =>
        Assert.Contains("Password", new LoginRequest { Email = "grupo@example.test" }.GetValidationErrors());
}
