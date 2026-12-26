import org.ibeet.glinttweaks.GlintTweaksDefaults;
import org.ibeet.glinttweaks.client.GlintTweaksMath;

/**
 * Pure-Java truth table for the glint timing math and option bounds.
 * Compiled and run by tools/test_offline.py with JDK 17.
 */
public final class GlintTweaksMathSelfTest {

    private static int passed;
    private static int total;

    private GlintTweaksMathSelfTest() {
    }

    public static void main(String[] args) {
        check("默认速度 0.5", GlintTweaksDefaults.DEFAULT_SPEED == 0.5F);
        check("默认强度 0.75", GlintTweaksDefaults.DEFAULT_STRENGTH == 0.75F);
        check("clamp 下界", GlintTweaksDefaults.clamp(-0.5F) == 0.0F);
        check("clamp 上界", GlintTweaksDefaults.clamp(1.5F) == 1.0F);
        check("clamp 原值", GlintTweaksDefaults.clamp(0.25F) == 0.25F);
        check("速度 1.0 = 旧 8x 时间", GlintTweaksMath.glintTimeMillis(1000L, 1.0F) == 8000L);
        check("速度 0.5 = 一半时间", GlintTweaksMath.glintTimeMillis(1000L, 0.5F) == 4000L);
        check("速度 0 = 静止", GlintTweaksMath.glintTimeMillis(1000L, 0.0F) == 0L);
        check("速度上界钳制", GlintTweaksMath.glintTimeMillis(1000L, 2.0F) == 8000L);
        check("速度下界钳制", GlintTweaksMath.glintTimeMillis(1000L, -1.0F) == 0L);
        check("横向周期 110000", GlintTweaksMath.horizontalOffset(110000L) == 0.0F);
        check("纵向周期 30000", GlintTweaksMath.verticalOffset(30000L) == 0.0F);
        check("横向偏移 8000", close(GlintTweaksMath.horizontalOffset(8000L), 8000.0F / 110000.0F));
        check("纵向偏移 8000", close(GlintTweaksMath.verticalOffset(8000L), 8000.0F / 30000.0F));

        System.out.printf("%d/%d PASS%n", passed, total);
        if (passed != total) {
            System.exit(1);
        }
    }

    private static void check(String name, boolean condition) {
        total++;
        if (condition) {
            passed++;
        } else {
            System.out.println("FAIL " + name);
        }
    }

    private static boolean close(float left, float right) {
        return Math.abs(left - right) < 0.000001F;
    }
}
