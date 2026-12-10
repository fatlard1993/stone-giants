package justfatlard.stone_giants.gametest;

import java.util.List;
import java.util.Map;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.resources.Identifier;

/**
 * This mod loads, and a world comes up with it installed.
 *
 * <p>At the full level it also checks the giants' composed voices load; {@link StoneGiantBehaviour}
 * holds the giant to the readme.
 */
public final class SmokeTest implements FabricClientGameTest {

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, "stone-giants-justfatlard", session -> {
			// The rise rumble, the turning scrape, the stamp's wind-up, the stamp and the throw are composed on the client from slowed rock
			// sounds: each has to load, keep its pattern, and name only sounds the game has.
			// Pandorical's client classes are not on this test's compile path, so it is asked by name.
			for (var voice : Map.of("rise", 4, "scrape", 4, "windup", 5, "stomp", 2, "throw", 1).entrySet()) {
				String name = voice.getKey();
				var id = Identifier.fromNamespaceAndPath("stone-giants-justfatlard", name);
				Object composed = context.computeOnClient(client -> call(strands(), null, "composed", id));
				if (composed == null) throw new AssertionError("the giant's " + name + " was not loaded as a composed sound");
				List<?> steps = (List<?>) call(composed.getClass(), composed, "pattern");
				if (steps.size() != voice.getValue()) throw new AssertionError("the giant's " + name + " lost its pattern: " + steps);
				for (Object named : (List<?>) call(composed.getClass(), composed, "sounds")) {
					if (context.computeOnClient(client -> client.getSoundManager().getSoundEvent((Identifier) named)) == null) {
						throw new AssertionError("the giant's " + name + " names " + named + ", which the game has no sound for");
					}
				}
			}
		});
	}

	private static Class<?> strands() {
		try {
			return Class.forName("justfatlard.pandorical.client.ambience.Strands");
		} catch (ClassNotFoundException e) {
			throw new AssertionError("Pandorical has no Strands to ask for composed sounds", e);
		}
	}

	private static Object call(Class<?> type, Object on, String method, Object... args) {
		try {
			for (var each : type.getMethods()) {
				if (each.getName().equals(method) && each.getParameterCount() == args.length) return each.invoke(on, args);
			}
		} catch (ReflectiveOperationException e) {
			throw new AssertionError("could not ask Pandorical's " + type.getSimpleName() + "." + method, e);
		}
		throw new AssertionError("Pandorical's " + type.getSimpleName() + " has no " + method);
	}
}
