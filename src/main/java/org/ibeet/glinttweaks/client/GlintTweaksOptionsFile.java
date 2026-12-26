package org.ibeet.glinttweaks.client;

import com.mojang.logging.LogUtils;
import org.ibeet.glinttweaks.GlintTweaksDefaults;
import org.slf4j.Logger;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/**
 * Reads and writes the two keys in {@code options.txt}.
 *
 * <p>1.18.2's {@code Options} uses a package-private {@code FieldAccess} callback,
 * which cannot be referenced from a mixin in another package without a
 * refmap-style accessor. To keep the production runtime free of remapping
 * requirements, the mod's Options mixin calls this helper at the tail of
 * {@code load()} and {@code save()}, after vanilla has closed the options file.
 * Only the two own keys are touched; all other lines are preserved.</p>
 */
public final class GlintTweaksOptionsFile {

    public static final String SPEED_KEY = "glintSpeed";
    public static final String STRENGTH_KEY = "glintStrength";

    private static final Logger LOGGER = LogUtils.getLogger();

    private GlintTweaksOptionsFile() {
    }

    public static void load(File file, GlintOptionsAccess options) {
        if (file == null || !file.isFile()) {
            return;
        }
        try {
            for (String line : Files.readAllLines(file.toPath(), StandardCharsets.UTF_8)) {
                int colon = line.indexOf(':');
                if (colon <= 0) {
                    continue;
                }
                String key = line.substring(0, colon).trim();
                String value = line.substring(colon + 1).trim();
                if (value.isEmpty()) {
                    continue;
                }
                try {
                    if (SPEED_KEY.equals(key)) {
                        options.glintTweaks$setGlintSpeed(Float.parseFloat(value));
                    } else if (STRENGTH_KEY.equals(key)) {
                        options.glintTweaks$setGlintStrength(Float.parseFloat(value));
                    }
                } catch (NumberFormatException ignored) {
                    // Keep the current value when options.txt contains a non-numeric entry.
                }
            }
        } catch (IOException exception) {
            LOGGER.warn("[glint_tweaks] Could not read glint options from {}", file, exception);
        }
    }

    public static void save(File file, GlintOptionsAccess options) {
        if (file == null || !file.isFile()) {
            return;
        }
        try {
            Path path = file.toPath();
            List<String> lines = Files.readAllLines(path, StandardCharsets.UTF_8);
            putOrReplace(lines, SPEED_KEY, options.glintTweaks$getGlintSpeed());
            putOrReplace(lines, STRENGTH_KEY, options.glintTweaks$getGlintStrength());
            Files.write(path, lines, StandardCharsets.UTF_8);
        } catch (IOException exception) {
            LOGGER.warn("[glint_tweaks] Could not write glint options to {}", file, exception);
        }
    }

    private static void putOrReplace(List<String> lines, String key, float value) {
        String replacement = key + ":" + Float.toString(GlintTweaksDefaults.clamp(value));
        for (int index = 0; index < lines.size(); index++) {
            if (lines.get(index).startsWith(key + ":")) {
                lines.set(index, replacement);
                return;
            }
        }
        lines.add(replacement);
    }
}
