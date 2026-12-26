package org.ibeet.glinttweaks.mixin;

import net.minecraft.client.Options;
import org.ibeet.glinttweaks.GlintTweaksDefaults;
import org.ibeet.glinttweaks.client.GlintOptionsAccess;
import org.ibeet.glinttweaks.client.GlintTweaksOptionsFile;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Adds the two glint values to {@code Options} and keeps them in sync with
 * {@code options.txt}.
 *
 * <p><b>Persistence:</b> 1.18.2's {@code Options.processOptions(FieldAccess)} uses a
 * package-private nested interface. The workspace has no Mixin annotation
 * processor/refmap, so rather than depending on remapped accessor names the
 * mixin writes/reads the two keys directly after vanilla's {@code load()} and
 * {@code save()} have finished with the file. The {@code load}/{@code save}
 * selectors are the official and SRG names; only one exists at runtime.</p>
 */
@Mixin(Options.class)
public abstract class OptionsMixin implements GlintOptionsAccess {

    @Unique
    private float glintTweaks$glintSpeed = GlintTweaksDefaults.DEFAULT_SPEED;

    @Unique
    private float glintTweaks$glintStrength = GlintTweaksDefaults.DEFAULT_STRENGTH;

    @Override
    public float glintTweaks$getGlintSpeed() {
        return this.glintTweaks$glintSpeed;
    }

    @Override
    public void glintTweaks$setGlintSpeed(float value) {
        this.glintTweaks$glintSpeed = GlintTweaksDefaults.clamp(value);
    }

    @Override
    public float glintTweaks$getGlintStrength() {
        return this.glintTweaks$glintStrength;
    }

    @Override
    public void glintTweaks$setGlintStrength(float value) {
        this.glintTweaks$glintStrength = GlintTweaksDefaults.clamp(value);
    }

    @Inject(method = {"load", "m_92140_"}, at = @At("TAIL"), remap = false)
    private void glinttweaks$afterLoad(CallbackInfo ci) {
        GlintTweaksOptionsFile.load(((Options) (Object) this).getFile(), this);
    }

    @Inject(method = {"save", "m_92169_"}, at = @At("TAIL"), remap = false)
    private void glinttweaks$afterSave(CallbackInfo ci) {
        GlintTweaksOptionsFile.save(((Options) (Object) this).getFile(), this);
    }
}
