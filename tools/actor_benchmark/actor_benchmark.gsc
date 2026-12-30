// Diagnostic world. AI types, animation trees and actions resolve in the game VFS.
#using_animtree("generic_human");

main()
{
    maps\_load::main();
    n = getcvarint("ab_count");
    mode = getcvar("ab_case");
    if (getcvar("ab_count") == "")
        n = 5;
    if (mode == "")
        mode = "standing";
    if (n < 0 || n > 32)
        return;
    if (mode == "empty")
        n = 0;
    allies = getentarray("ab_ally", "targetname");
    axis = getentarray("ab_axis", "targetname");
    setcullfog(2048, 8192, 0.6, 0.7, 0.8, 0);
    // Per-run witnesses. Sight is sampled once for each opposing pair.
    setcvar("ab_contact", "0");
    setcvar("ab_anim_request", "0");
    setcvar("ab_anim_playing", "0");
    setcvar("ab_anim_done", "0");
    setcvar("ab_damage_hit", "0");
    setcvar("ab_last_spawn", "0");
    setcvar("ab_wait_done", "0");
    contact = mode == "combat" || mode == "detect" || mode == "cover";
    setcvar("ab_phase", "1");
    if (mode == "follow")
        level.player setfriendlychain(getnode("ab_anchor", "targetname"));
    for (i = 0; i < n; i++)
    {
        if (mode == "spawn")
        {
            // One visible reinforcement each server tick. Keep every factory check.
            wait 0.05;
            actor = allies[i] stalingradspawn();
            if (i == n - 1 && isdefined(actor))
                setcvar("ab_last_spawn", "1");
        }
        else if (mode == "cover" && n == 2)
        {
            // Use existing opposing spawn rows away from the player.
            if (i == 0)
                actor = axis[28] dospawn();
            else
                actor = allies[9] dospawn();
        }
        else if (contact && i % 2 == 0)
            actor = axis[i] dospawn();
        else
            actor = allies[i] dospawn();
        if (contact && i % 2 == 0)
            first = actor;
        if (isdefined(actor))
        {
            if (mode == "detect")
                actor.pacifist = 1;
            if (mode == "combat" || mode == "cover")
                actor.pacifist = 0;
            if (contact && i % 2 == 1 && isdefined(first))
                first thread observe(actor);
            actor thread action(mode, i);
        }
    }
}

observe(peer)
{
    self endon("death");
    wait 0.5;
    if (isdefined(peer) && isalive(peer))
    {
        seen = self cansee(peer);
        if (seen)
            setcvar("ab_contact", "1");
    }
}

action(mode, slot)
{
    self endon("death");
    if (mode == "waiting")
    {
        wait 0.2;
        if (!isalive(self))
            return;
        if (slot == 0)
            setcvar("ab_wait_done", "1");
        while (1)
        {
            wait 0.2;
            if (!isalive(self))
                return;
        }
    }
    if (mode == "move")
        self setgoalpos(self.origin + (960,0,0));
    if (mode == "follow")
        self setgoalentity(level.player);
    if (mode == "opposing")
    {
        if (self.origin[0] < 0)
            self setgoalpos(self.origin + (1600,0,0));
        else
            self setgoalpos(self.origin - (1600,0,0));
    }
    if (mode == "cover")
    {
        duel = getcvarint("ab_count") == 2;
        if (self.origin[0] < 0)
            firstGoal = self.origin + (160,0,0);
        else
            firstGoal = self.origin - (160,0,0);
        // Spawn rows straddle the grid. Give each actor a distinct node.
        if (duel && slot == 0)
            firstGoal = firstGoal + (0,80,0);
        else if (duel)
            firstGoal = firstGoal - (0,80,0);
        else if (firstGoal[1] < 0)
            firstGoal = firstGoal - (0,80,0);
        else
            firstGoal = firstGoal + (0,80,0);
        // spawn_think publishes its script_radius on the next AI tick.
        self.script_radius = 4;
        self setgoalpos(firstGoal);
        // Keep the remaining ranks in place. The front pair can each move
        // one step toward the centre without competing for the next node.
        if (slot > 1 || getcvarint("ab_count") == 1)
            return;
        self waittill("goal");
        while (distancesquared(self.origin, firstGoal) >= 9)
            self waittill("goal");
        // The last step into range precedes the stop and crouch.
        wait 2.5;
        if (!isalive(self))
            return;
        if (duel && slot == 1)
            self setgoalpos(firstGoal - (0,160,0));
        else
            self setgoalpos(firstGoal + (0,160,0));
    }
    if (mode == "damage")
    {
        // GAME ignores hits during the fresh-load pause (1100 ms).
        // Keep both the non-lethal and lethal hit outside that window.
        wait 1.5;
        before = self.health;
        if (before > 5)
        {
            self dodamage(5, level.player.origin);
            if (slot == 0 && self.health < before)
                setcvar("ab_damage_hit", "1");
            wait 1.5;
            if (isalive(self))
                self dodamage(before + 1, level.player.origin);
        }
    }
    if (mode == "animation")
    {
        wait 0.5;
        if (slot == 0)
            setcvar("ab_anim_request", "1");
        self animscripted("ab_patrol_complete", self.origin, self.angles, %patrolstand_look, "normal", %body);
        if (slot == 0)
        {
            wait 0.25;
            sample = self getanimtime(%patrolstand_look);
            wait 0.1;
            later = self getanimtime(%patrolstand_look);
            if (sample > 0 && later > sample && later < 1)
                setcvar("ab_anim_playing", "1");
            self waittillmatch("ab_patrol_complete", "end");
            setcvar("ab_anim_done", "1");
        }
    }
}
