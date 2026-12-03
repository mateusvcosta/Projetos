using Microsoft.AspNetCore.Mvc;
using MongoDB.Bson;
using TunaEngine.ChecklistsService.Interfaces;
using TunaEngine.ChecklistsService.Models;

namespace TunaEngine.ChecklistsService.Controllers;

[ApiController]
[Route("api/checklists")]
public sealed class ChecklistsController(ChecklistsInterface service) : ControllerBase
{
    [HttpGet]
    public async Task<ActionResult<IReadOnlyList<Checklists>>> GetAll(CancellationToken cancellationToken) =>
        Ok(await service.GetAll(cancellationToken));

    [HttpGet("{id}")]
    public async Task<ActionResult<Checklists>> GetById(string id, CancellationToken cancellationToken)
    {
        if (!ObjectId.TryParse(id, out _))
        {
            return BadRequest(new { error = "The checklist id must be a MongoDB ObjectId." });
        }

        var item = await service.GetById(id, cancellationToken);
        return item is null ? NotFound() : Ok(item);
    }

    [HttpPost]
    public async Task<ActionResult<Checklists>> Create(
        [FromBody] ChecklistsRequest request,
        CancellationToken cancellationToken)
    {
        var errors = request.GetValidationErrors();
        if (errors.Count > 0)
        {
            return BadRequest(new ValidationProblemDetails(errors));
        }

        var item = await service.Create(request, cancellationToken);
        return CreatedAtAction(nameof(GetById), new { id = item.Id }, item);
    }

    [HttpPut("{id}")]
    public async Task<IActionResult> Update(
        string id, [FromBody] ChecklistsRequest request, CancellationToken cancellationToken)
    {
        if (!ObjectId.TryParse(id, out _))
        {
            return BadRequest(new { error = "The checklist id must be a MongoDB ObjectId." });
        }

        var errors = request.GetValidationErrors(requireBusinessId: true);
        if (errors.Count > 0)
        {
            return BadRequest(new ValidationProblemDetails(errors));
        }

        return await service.Update(id, request, cancellationToken) ? NoContent() : NotFound();
    }
    [HttpDelete("{id}")]
    public async Task<IActionResult> Delete(string id, CancellationToken cancellationToken)
    {
        if (!ObjectId.TryParse(id, out _))
        {
            return BadRequest(new {error = "The checklist id must be a MongoDB ObjectId."});
        }
        return await service.Delete(id, cancellationToken) ? NoContent() : NotFound();
    }
}