package org.ibeet.glinttweaks.client;

import net.minecraft.client.Option;
import net.minecraft.client.ProgressOption;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TranslatableComponent;

/**
 * The two option definitions appended to the vanilla settings screens.
 *
 * <p>1.18.2 still uses {@link ProgressOption} (there is no {@code OptionInstance}).
 * The range is 0..1 and the labels/percent formatting match the 1.21.1 options.
 * The translation keys live in this mod's own language namespace; the language
 * manager merges every resource namespace.</p>
 */
public final class GlintTweaksOptions {

    private static final String SPEED_KEY = "options.glintSpeed";
    private static final String STRENGTH_KEY = "options.glintStrength";
    private static final String SPEED_TOOLTIP_KEY = SPEED_KEY + ".tooltip";
    private static final String STRENGTH_TOOLTIP_KEY = STRENGTH_KEY + ".tooltip";

    public static final ProgressOption GLINT_SPEED = new ProgressOption(
            SPEED_KEY, 0.0D, 1.0D, 0.0F,
            options -> (double) GlintTweaksValues.glintSpeed(options),
            (options, value) -> GlintTweaksValues.setGlintSpeed(options, value),
            (options, option) -> percentLabel(SPEED_KEY, options, option),
            minecraft -> minecraft.font.split(new TranslatableComponent(SPEED_TOOLTIP_KEY), 200));

    public static final ProgressOption GLINT_STRENGTH = new ProgressOption(
            STRENGTH_KEY, 0.0D, 1.0D, 0.0F,
            options -> (double) GlintTweaksValues.glintStrength(options),
            (options, value) -> GlintTweaksValues.setGlintStrength(options, value),
            (options, option) -> percentLabel(STRENGTH_KEY, options, option),
            minecraft -> minecraft.font.split(new TranslatableComponent(STRENGTH_TOOLTIP_KEY), 200));

    private GlintTweaksOptions() {
    }

    /**
     * Video Settings and Accessibility Options are the only 1.18.2 option arrays
     * that contain both effect-scale sliders. Checking for the pair keeps the
     * append scoped to those two screens without screen-specific mixins.
     */
    public static boolean shouldAppend(Option[] options) {
        if (options == null) {
            return false;
        }
        boolean fovEffects = false;
        boolean screenEffects = false;
        for (Option option : options) {
            if (option == Option.FOV_EFFECTS_SCALE) {
                fovEffects = true;
            } else if (option == Option.SCREEN_EFFECTS_SCALE) {
                screenEffects = true;
            }
            if (fovEffects && screenEffects) {
                return true;
            }
        }
        return false;
    }

    /**
     * Returns a copy of {@code base} with the two glint options appended. Keeps
     * the screen's original static array untouched, so reopening or resizing the
     * screen never accumulates duplicates.
     */
    public static Option[] append(Option[] base) {
        Option[] source = base == null ? new Option[0] : base;
        boolean hasSpeed = contains(source, GLINT_SPEED);
        boolean hasStrength = contains(source, GLINT_STRENGTH);
        if (hasSpeed && hasStrength) {
            return source;
        }
        Option[] result = new Option[source.length + (hasSpeed ? 0 : 1) + (hasStrength ? 0 : 1)];
        System.arraycopy(source, 0, result, 0, source.length);
        int index = source.length;
        if (!hasSpeed) {
            result[index++] = GLINT_SPEED;
        }
        if (!hasStrength) {
            result[index] = GLINT_STRENGTH;
        }
        return result;
    }

    private static boolean contains(Option[] options, Option needle) {
        for (Option option : options) {
            if (option == needle) {
                return true;
            }
        }
        return false;
    }

    private static Component percentLabel(String captionKey, net.minecraft.client.Options options, ProgressOption option) {
        return new TranslatableComponent("options.percent_value",
                new TranslatableComponent(captionKey),
                (int) (option.toPct(option.get(options)) * 100.0D));
    }
}
