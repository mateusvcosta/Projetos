using MongoDB.Driver;
using TunaEngine.ChecklistsService.Interfaces;
using TunaEngine.ChecklistsService.Models;
using TunaEngine.ChecklistsService.Services;
using TunaEngine.ChecklistsService.Settings;


var builder = WebApplication.CreateBuilder(args);
var mongoSettings = builder.Configuration.GetSection(MongoDbSettings.SectionName).Get<MongoDbSettings>()
    ?? throw new InvalidOperationException("MongoDB configuration is missing.");

// Add services to the container.
// Learn more about configuring OpenAPI at https://aka.ms/aspnet/openapi

if (string.IsNullOrWhiteSpace(mongoSettings.ConnectionString))
{
    throw new InvalidOperationException(
        "MongoDB connection string is missing. Set MongoDb__ConnectionString.");
}
builder.Services.AddOpenApi();
builder.Services.AddSingleton(mongoSettings);
builder.Services.AddSingleton<IMongoClient>(_ => new MongoClient(mongoSettings.ConnectionString));
builder.Services.AddSingleton(provider =>
    provider.GetRequiredService<IMongoClient>()
        .GetDatabase(mongoSettings.ChecklistsDatabaseName)
        .GetCollection<Checklists>(mongoSettings.ChecklistsCollectionName));
builder.Services.AddSingleton(provider =>
    provider.GetRequiredService<IMongoClient>()
        .GetDatabase(mongoSettings.ChecklistsDatabaseName)
        .GetCollection<MongoDB.Bson.BsonDocument>("Sequences"));
builder.Services.AddSingleton<SequenceGenerator>();
builder.Services.AddScoped<ChecklistsInterface, ChecklistsService>();       
builder.Services.AddControllers();

var app = builder.Build();
app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "TunaEngine.ChecklistsService" }));
app.MapGet("/health/live", () => Results.Ok(new { status = "ok", service = "TunaEngine.ChecklistsService" }));
app.MapGet("/health/ready", async () =>
{
    try
    {
        await app.Services.GetRequiredService<IMongoClient>()
            .GetDatabase(mongoSettings.ChecklistsDatabaseName)
            .RunCommandAsync<MongoDB.Bson.BsonDocument>(
                MongoDB.Bson.BsonDocument.Parse("{ ping: 1 }"));
        return Results.Ok(new { status = "ready", service = "TunaEngine.ChecklistsService" });
    }
    catch (Exception exception)
    {
        app.Logger.LogWarning(exception, "Readiness check failed.");
        return Results.StatusCode(StatusCodes.Status503ServiceUnavailable);
    }
});
app.MapControllers();
app.Run();