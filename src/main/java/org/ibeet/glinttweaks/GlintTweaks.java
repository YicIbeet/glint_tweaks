package org.ibeet.glinttweaks;

import com.mojang.logging.LogUtils;
import net.minecraftforge.fml.common.Mod;
import org.slf4j.Logger;

/**
 * Enchantment Glint Tweaks (附魔光效调整) — 1.18.2 / Forge 40.3.11, client only.
 *
 * <p>Backports the vanilla {@code Glint Speed} and {@code Glint Strength} options
 * (added in Minecraft 1.19.4) to 1.18.2. Both sliders are added to Video Settings
 * and Accessibility Options, and their values are stored in options.txt as
 * {@code glintSpeed} and {@code glintStrength}. The rendering itself is handled by
 * client mixins; this entry point only logs the loaded version.</p>
 *
 * <p>1.18.2's {@code @Mod} has no {@code dist} element, so the main class must not
 * reference client-only classes. The mixin config is client-only.</p>
 */
@Mod(GlintTweaks.MOD_ID)
public final class GlintTweaks {

    public static final String MOD_ID = "glint_tweaks";

    private static final Logger LOGGER = LogUtils.getLogger();

    public GlintTweaks() {
        LOGGER.info("[glint_tweaks] v{} loaded - vanilla Glint Speed and Glint Strength options are available",
                GlintTweaksMetadata.MOD_VERSION);
    }
}
