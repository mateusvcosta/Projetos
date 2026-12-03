namespace TunaEngine.MembersService.Models;

public sealed record LoginResponse(
    string Id,
    string MemberId,
    string Name,
    string Email,
    string? RoleId);

