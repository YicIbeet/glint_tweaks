package org.ibeet.glinttweaks.mixin;

import net.minecraft.client.Option;
import net.minecraft.client.gui.components.OptionsList;
import org.ibeet.glinttweaks.client.GlintTweaksOptions;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * Appends the two glint sliders to the Video Settings and Accessibility Options
 * lists.
 *
 * <p>In 1.18.2 both screens build an {@code Option[]} that contains both
 * {@code Option.FOV_EFFECTS_SCALE} and {@code Option.SCREEN_EFFECTS_SCALE}; no
 * other screen contains that pair (checked against the 1.18.2 class table).
 * Patching the list rather than either screen avoids screen-specific
 * constructor/method targets and any static-final array mutation.</p>
 *
 * <p>The two annotations are the official and SRG selectors for the
 * {@code addSmall(Option[])} overload. Neither is remapped by ForgeGradle;</p>
 * exactly one exists in each environment, and the other is skipped.</p>
 */
@Mixin(OptionsList.class)
public abstract class OptionsListMixin {

    // The target addSmall(Option[]) is an instance method, so these handlers must not be static.
    @ModifyVariable(method = "addSmall([Lnet/minecraft/client/Option;)V",
            at = @At("HEAD"), argsOnly = true, index = 1, remap = false, require = 0)
    private Option[] glinttweaks$appendGlintOptionsDev(Option[] options) {
        return maybeAppend(options);
    }

    @ModifyVariable(method = "m_94476_([Lnet/minecraft/client/Option;)V",
            at = @At("HEAD"), argsOnly = true, index = 1, remap = false, require = 0)
    private Option[] glinttweaks$appendGlintOptions(Option[] options) {
        return maybeAppend(options);
    }

    private static Option[] maybeAppend(Option[] options) {
        return GlintTweaksOptions.shouldAppend(options)
                ? GlintTweaksOptions.append(options)
                : options;
    }
}
