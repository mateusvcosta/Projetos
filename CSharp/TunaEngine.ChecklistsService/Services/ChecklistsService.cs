using MongoDB.Bson;
using MongoDB.Driver;
using TunaEngine.ChecklistsService.Interfaces;
using TunaEngine.ChecklistsService.Models;

namespace TunaEngine.ChecklistsService.Services;

public sealed class ChecklistsService(
    IMongoCollection<Checklists> checklists,
    SequenceGenerator sequences) : ChecklistsInterface
{
    public async Task<IReadOnlyList<Checklists>> GetAll(
        CancellationToken cancellationToken) =>
        await checklists.Find(FilterDefinition<Checklists>.Empty)
            .ToListAsync(cancellationToken);

    public async Task<Checklists?> GetById(
        string id,
        CancellationToken cancellationToken) =>
        await checklists.Find(item => item.Id == id)
            .FirstOrDefaultAsync(cancellationToken);

    public async Task<Checklists> Create(
        ChecklistsRequest request,
        CancellationToken cancellationToken)
    {
        var item = request.ToDocument(ObjectId.GenerateNewId().ToString());
        item.Id_Checklist = await sequences.NextAsync("checklists", "CHK", cancellationToken);
        await checklists.InsertOneAsync(item, cancellationToken: cancellationToken);
        return item;
    }

    public async Task<bool> Update(
        string id,
        ChecklistsRequest request,
        CancellationToken cancellationToken)
    {
        var update = Builders<Checklists>.Update
            .Set(item => item.Id_Checklist, request.Id_Checklist!.Trim())
            .Set(item => item.Checklist_Name, request.Checklist_Name!.Trim())
            .Set(item => item.Date_Created, request.Date_Created!.Value.ToUniversalTime());

        var result = await checklists.UpdateOneAsync(
            item => item.Id == id,
            update,
            cancellationToken: cancellationToken);

        return result.MatchedCount > 0;
    }

    public async Task<bool> Delete(
        string id,
        CancellationToken cancellationToken)
    {
        var result = await checklists.DeleteOneAsync(
            item => item.Id == id,
            cancellationToken);

        return result.DeletedCount > 0;
    }
}