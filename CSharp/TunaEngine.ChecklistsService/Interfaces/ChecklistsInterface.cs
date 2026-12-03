using TunaEngine.ChecklistsService.Models;

namespace TunaEngine.ChecklistsService.Interfaces;

public interface ChecklistsInterface
{
    Task<IReadOnlyList<Checklists>> GetAll(CancellationToken cancellationToken);
    Task<Checklists?> GetById(string id, CancellationToken cancellationToken);
    Task<Checklists> Create(ChecklistsRequest request, CancellationToken cancellationToken);
    Task<bool> Update(string id, ChecklistsRequest request, CancellationToken cancellationToken);
    Task<bool> Delete(string id, CancellationToken cancellationToken);
}