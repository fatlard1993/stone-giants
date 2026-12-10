package justfatlard.stone_giants;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import justfatlard.pandorical.api.PandoricalApi;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

/**
 * Tells each player's richer ambience how near the nearest giant on the move is, as
 * {@code value("stone-giants-justfatlard:walking")}: 1 beside one, 0 past earshot. The strand
 * that listens ships in this mod's assets and thuds far off, where the giant's own steps do not
 * reach.
 */
final class FarFootfalls {
	private FarFootfalls() {}

	static final String VALUE = Main.MOD_ID + ":walking";
	/** A giant is heard walking this far off; its own steps carry sixteen. */
	private static final double EARSHOT = 96.0;
	private static final int EVERY = 20;

	private static final Map<UUID, Float> told = new HashMap<>();

	static void register() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			if (server.getTickCount() % EVERY != 0) return;
			for (ServerPlayer player : server.getPlayerList().getPlayers()) tell(player);
		});
		ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> told.remove(handler.getPlayer().getUUID()));
	}

	private static void tell(ServerPlayer player) {
		double nearest = EARSHOT;
		ServerLevel level = player.level();
		for (StoneGiant giant : level.getEntitiesOfClass(StoneGiant.class, player.getBoundingBox().inflate(EARSHOT),
				giant -> !giant.isAsleep() && giant.getDeltaMovement().horizontalDistanceSqr() > 1.0E-4)) {
			nearest = Math.min(nearest, giant.distanceTo(player));
		}
		float near = (float) (1.0 - nearest / EARSHOT);
		Float was = told.get(player.getUUID());
		if (was != null && Math.abs(was - near) < 0.05F) return;
		told.put(player.getUUID(), near);
		PandoricalApi.setAmbience(player, VALUE, near);
	}
}
