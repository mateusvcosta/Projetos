using TunaEngine.ChecklistsService.Models;

namespace TunaEngine.ChecklistsService.Models;

public sealed class ChecklistsRequest
{
    public string? Id_Checklist { get; set; }
    public string? Checklist_Name { get; set; }
    public DateTime? Date_Created { get; set; }

    public Dictionary<string, string[]> GetValidationErrors(bool requireBusinessId = false)
    {
        var errors = new Dictionary<string, string[]>();

        if (requireBusinessId && string.IsNullOrWhiteSpace(Id_Checklist))
        {
            errors[nameof(Id_Checklist)] = ["Checklist id is required."];
        }

        if (string.IsNullOrWhiteSpace(Checklist_Name))
        {
            errors[nameof(Checklist_Name)] = ["Checklist name is required."];
        }

        if (Date_Created is null)
        {
            errors[nameof(Date_Created)] = ["Checklist creation date is required."];
        }

        return errors;
    }

    public Checklists ToDocument(string id) => new()
    {
        Id = id,
        Id_Checklist = Id_Checklist?.Trim() ?? "",
        Checklist_Name = Checklist_Name!.Trim(),
        Date_Created = Date_Created!.Value.ToUniversalTime()
    };
}