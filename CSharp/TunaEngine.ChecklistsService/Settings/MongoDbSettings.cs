namespace TunaEngine.ChecklistsService.Settings;

public sealed class MongoDbSettings
{
    public const string SectionName = "MongoDb";
    public string ConnectionString { get; set; } = "";
    public string ChecklistsDatabaseName { get; set; } = "Checklists";
    public string ChecklistsCollectionName { get; set; } = "Checklists";
}