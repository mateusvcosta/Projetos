using MongoDB.Bson;
using MongoDB.Bson.Serialization.Attributes;

namespace TunaEngine.ChecklistsService.Models;

public sealed class Checklists
{
    [BsonId]
    [BsonRepresentation(BsonType.ObjectId)]
    public string Id { get; set; } = "";

    [BsonElement("Id_Checklist")]
    public string Id_Checklist { get; set; } = "";

    [BsonElement("Checklist_Name")]
    public string Checklist_Name { get; set; } = "";

    [BsonElement("Date_Created")]
    [BsonDateTimeOptions(Kind = DateTimeKind.Utc)]
    public DateTime Date_Created { get; set; }
}
