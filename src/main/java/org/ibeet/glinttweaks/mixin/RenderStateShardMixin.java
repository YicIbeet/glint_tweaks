package org.ibeet.glinttweaks.mixin;

import com.mojang.blaze3d.shaders.Uniform;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.math.Matrix4f;
import com.mojang.math.Vector3f;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Options;
import net.minecraft.client.renderer.RenderStateShard;
import net.minecraft.client.renderer.ShaderInstance;
import org.ibeet.glinttweaks.client.GlintTweaksMath;
import org.ibeet.glinttweaks.client.GlintTweaksValues;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Applies the two glint options at the vanilla glint render-state hook.
 *
 * <p>{@code setupGlintTexturing(float)} is called by both
 * {@code GLINT_TEXTURING} and {@code ENTITY_GLINT_TEXTURING}. At that point the
 * composite render state has already run the shader state (texture, shader,
 * ... , texturing are applied in that order), so {@link RenderSystem#getShader()}
 * is the current glint shader. {@code Uniform#set} only marks the uniform dirty;
 * the later {@code ShaderInstance#apply()} uploads it after binding the program.</p>
 *
 * <p>Both the method selector and the SRG name are included because ForgeGradle 6
 * does not remap Mixin annotation strings. Only one name exists at runtime.</p>
 */
@Mixin(RenderStateShard.class)
public abstract class RenderStateShardMixin {

    @Inject(method = {"setupGlintTexturing", "m_110186_"},
            at = @At("HEAD"), cancellable = true, remap = false)
    private static void glinttweaks$setupGlintTexturing(float scale, CallbackInfo ci) {
        Minecraft minecraft = Minecraft.getInstance();
        Options options = minecraft == null ? null : minecraft.options;
        float speed = GlintTweaksValues.glintSpeed(options);
        float strength = GlintTweaksValues.glintStrength(options);

        long time = GlintTweaksMath.glintTimeMillis(Util.getMillis(), speed);
        float horizontal = GlintTweaksMath.horizontalOffset(time);
        float vertical = GlintTweaksMath.verticalOffset(time);

        Matrix4f matrix = Matrix4f.createTranslateMatrix(-horizontal, vertical, 0.0F);
        matrix.multiply(Vector3f.ZP.rotationDegrees(10.0F));
        matrix.multiply(Matrix4f.createScaleMatrix(scale, scale, scale));
        RenderSystem.setTextureMatrix(matrix);

        ShaderInstance shader = RenderSystem.getShader();
        if (shader != null) {
            Uniform glintAlpha = shader.getUniform("GlintAlpha");
            if (glintAlpha != null) {
                glintAlpha.set(strength);
            }
        }

        ci.cancel();
    }
}
