package justfatlard.stone_giants.gametest;

import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import justfatlard.stone_giants.StoneGiants;
import justfatlard.stone_giants.Variety;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * Each giant's egg sits at its own name among vanilla's overworld monsters in Spawn Eggs, which
 * that group keeps alphabetical: crag after the breeze, frost after the elder guardian, mossy and
 * peak after the guardian, shore after the phantom.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	private static final String MOD_ID = "stone-giants-justfatlard";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> CreativePlacing.check(session, MOD_ID)
			.after(CreativeModeTabs.SPAWN_EGGS, Items.BREEZE_SPAWN_EGG, StoneGiants.egg(Variety.CRAGGY))
			.after(CreativeModeTabs.SPAWN_EGGS, Items.ELDER_GUARDIAN_SPAWN_EGG, StoneGiants.egg(Variety.FROST))
			.after(CreativeModeTabs.SPAWN_EGGS, Items.GUARDIAN_SPAWN_EGG, StoneGiants.egg(Variety.MOSSY), StoneGiants.egg(Variety.PEAK))
			.after(CreativeModeTabs.SPAWN_EGGS, Items.PHANTOM_SPAWN_EGG, StoneGiants.egg(Variety.SHORE))
			.verify());
		System.out.println("[stone-giants test] PASSED CreativeTabPlacing");
	}
}
