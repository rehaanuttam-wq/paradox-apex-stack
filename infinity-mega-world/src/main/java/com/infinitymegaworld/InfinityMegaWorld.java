package com.infinitymegaworld;

import net.fabricmc.api.ModInitializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Infinity Mega World Cinematic Edition.
 *
 * The visual overhaul itself is delivered declaratively: every texture under
 * this mod's assets/minecraft/ tree is applied automatically by the resource
 * loader for as long as the mod is installed, so no registration code (and no
 * Fabric API dependency) is required. The companion shader pack lives in the
 * shaderpacks folder and is loaded by Iris or OptiFine, not by this class.
 */
public class InfinityMegaWorld implements ModInitializer {

    public static final String MOD_ID = "infinitymegaworld";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    @Override
    public void onInitialize() {
        LOGGER.info("Infinity Mega World Cinematic Edition {} initialized.", ModVersion.VERSION);
        LOGGER.info("Enhanced textures are active. For full cinematic visuals, enable the "
                + "'InfinityMegaWorld-Cinematic' shader pack via Iris or OptiFine.");
    }
}
