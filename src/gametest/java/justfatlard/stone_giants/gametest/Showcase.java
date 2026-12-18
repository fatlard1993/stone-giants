package justfatlard.stone_giants.gametest;

import justfatlard.pandorical.api.PandoricalApi;
import justfatlard.pandorical.gametest.Pictures;
import justfatlard.stone_giants.StoneGiant;
import justfatlard.stone_giants.StoneGiants;
import justfatlard.stone_giants.Variety;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.phys.Vec3;

/**
 * The pictures for the readme: a mossy giant standing up beside another still asleep as an outcrop,
 * in a meadow, and every kind of giant side by side.
 */
public final class Showcase implements FabricClientGameTest {
	private static final long SEED = 20261218L;

	@Override
	public void runTest(ClientGameTestContext context) {
		// Only a picture comes of this, so without -Ppictures its world is not built at all.
		if (!Pictures.wanted()) return;
		try (TestSingleplayerContext world = Pictures.world(context, SEED)) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			server.waitFor(s -> PandoricalApi.isContentReady(connection.getServerPlayer()));
			Pictures.stage(context, server, Pictures.MORNING);

			BlockPos meadow = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				BlockPos flat = Pictures.flattest(s.overworld(), spawn, "minecraft:meadow", 1500, 20);
				if (flat == null) flat = Pictures.flattest(s.overworld(), spawn, "minecraft:plains", 600, 20);
				return flat == null ? spawn : flat;
			});
			Pictures.look(server, Vec3.atBottomCenterOf(meadow).add(0, 8, -14), Vec3.atBottomCenterOf(meadow));
			Pictures.settle(context, connection);
			Vec3 pair = server.computeOnServer(s -> {
				ServerLevel level = s.overworld();
				BlockPos ground = Pictures.ground(level, meadow.getX(), meadow.getZ());
				Pictures.clearAround(level, ground, 12, 12);
				asleep(level, Pictures.ground(level, ground.getX() - 4, ground.getZ()));
				BlockPos feet = Pictures.ground(level, ground.getX() + 3, ground.getZ());
				stood(level, Variety.MOSSY, Vec3.atBottomCenterOf(feet), 200F);
				return Vec3.atBottomCenterOf(ground);
			});
			context.waitTicks(20);
			Vec3 subject = pair.add(0, 2.2, 0);
			Vec3 camera = server.computeOnServer(s -> Pictures.vantage(s.overworld(), subject, 13, 1.5, 200));
			if (camera == null) throw new AssertionError("nowhere near the giants can see them");
			Pictures.look(server, camera, subject);
			Pictures.shoot(context, connection, "stone-giant-waking");

			// Every kind of giant in a row, on level ground with room for the largest.
			BlockPos field = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				BlockPos flat = Pictures.flattest(s.overworld(), spawn, "minecraft:plains", 800, 48);
				return flat == null ? spawn : flat;
			});
			Pictures.look(server, Vec3.atBottomCenterOf(field).add(0, 8, -20), Vec3.atBottomCenterOf(field));
			Pictures.settle(context, connection);
			Vec3 row = server.computeOnServer(s -> {
				ServerLevel level = s.overworld();
				BlockPos ground = Pictures.ground(level, field.getX(), field.getZ());
				Pictures.clearAround(level, ground, 28, 14);
				for (Variety variety : Variety.values()) {
					double dx = (variety.ordinal() - (Variety.values().length - 1) / 2.0) * -9.0;
					BlockPos feet = Pictures.ground(level, (int) Math.floor(ground.getX() + dx), ground.getZ());
					stood(level, variety, Vec3.atBottomCenterOf(feet), 180F);
				}
				return Vec3.atBottomCenterOf(ground);
			});
			context.waitTicks(20);
			Vec3 middle = row.add(0, 3.5, 0);
			Vec3 front = server.computeOnServer(s -> Pictures.vantage(s.overworld(), middle, 24, 1.5, 180));
			if (front == null) throw new AssertionError("nowhere near the row of giants can see it");
			Pictures.look(server, front, middle);
			Pictures.shoot(context, connection, "stone-giant-varieties");
		}
	}

	/** Lain down as rock, facing the camera's side. */
	private static StoneGiant asleep(ServerLevel level, BlockPos feet) {
		StoneGiant giant = StoneGiants.type(Variety.MOSSY).create(level, EntitySpawnReason.COMMAND);
		giant.snapTo(feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5, 200F, 0F);
		level.addFreshEntity(giant);
		if (!giant.settle(level)) throw new AssertionError("no room to lay a giant down at " + feet);
		return giant;
	}

	/** Up and still, turned to {@code yaw}. */
	private static StoneGiant stood(ServerLevel level, Variety variety, Vec3 at, float yaw) {
		StoneGiant giant = StoneGiants.type(variety).create(level, EntitySpawnReason.COMMAND);
		giant.snapTo(at.x, at.y, at.z, yaw, 0F);
		giant.setYHeadRot(yaw);
		giant.setYBodyRot(yaw);
		giant.setNoAi(true);
		level.addFreshEntity(giant);
		return giant;
	}
}
