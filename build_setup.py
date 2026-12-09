import os

files = {
    "build.gradle": '''plugins {
    id 'fabric-loom' version '1.9-SNAPSHOT'
    id 'maven-publish'
}

version = "0.1-beta"
group = "com.arsenal.guns"

base {
    archivesName = "arsenal-guns-mod"
}

repositories {
    mavenCentral()
}

dependencies {
    minecraft "com.mojang:minecraft:1.21.11"
    mappings "net.fabricmc:yarn:1.21.11+build.1:v2"
    modImplementation "net.fabricmc:fabric-loader:0.16.10"
    modImplementation "net.fabricmc.fabric-api:fabric-api:0.115.0+1.21.11"
}

processResources {
    inputs.property "version", project.version
    filesMatching("fabric.mod.json") {
        expand "version": project.version
    }
}

tasks.withType(JavaCompile).configureEach {
    it.options.release = 21
}

java {
    withSourcesJar()
    sourceCompatibility = JavaVersion.VERSION_21
    targetCompatibility = JavaVersion.VERSION_21
}
''',

    "settings.gradle": '''pluginManagement {
    repositories {
        maven {
            name = 'Fabric'
            url = 'https://fabricmc.net'
        }
        mavenCentral()
        gradlePluginPortal()
    }
}
''',

    "gradle.properties": '''org.gradle.jvmargs=-Xmx2G
org.gradle.parallel=true
''',

    ".github/workflows/build.yml": '''name: Build Mod
on:
  push:
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          java-version: '21'
          distribution: 'temurin'
      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.10.2'
      - name: Build Jar
        run: gradle build
      - name: Upload Mod Jar
        uses: actions/upload-artifact@v4
        with:
          name: arsenal-guns-mod_0.1-beta
          path: build/libs/*.jar
''',

    "src/main/java/com/arsenal/guns/ArsenalGunsMod.java": '''package com.arsenal.guns;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

public class ArsenalGunsMod implements ModInitializer {
    public static final String MOD_ID = "arsenalguns";

    public static final RegistryKey<Item> AMMO_KEY = RegistryKey.of(RegistryKeys.ITEM, Identifier.of(MOD_ID, "ammo_545"));
    public static final Item AMMO_545 = Registry.register(Registries.ITEM, AMMO_KEY,
            new Item(new Item.Settings().registryKey(AMMO_KEY)));

    public static final RegistryKey<Item> AKS_KEY = RegistryKey.of(RegistryKeys.ITEM, Identifier.of(MOD_ID, "aks74u"));
    public static final Item AKS74U = Registry.register(Registries.ITEM, AKS_KEY,
            new Aks74uItem(new Item.Settings().registryKey(AKS_KEY).maxCount(1)));

    public static final ItemGroup ARSENAL_GROUP = Registry.register(Registries.ITEM_GROUP,
            Identifier.of(MOD_ID, "tab"),
            FabricItemGroup.builder()
                    .icon(() -> new ItemStack(AKS74U))
                    .displayName(Text.translatable("itemGroup.arsenalguns.tab"))
                    .entries((context, entries) -> {
                        entries.add(AKS74U);
                        entries.add(AMMO_545);
                    }).build());

    public record ReloadPayload() implements CustomPayload {
        public static final Id<ReloadPayload> ID = new Id<>(Identifier.of(MOD_ID, "reload"));
        public static final PacketCodec<RegistryByteBuf, ReloadPayload> CODEC = PacketCodec.unit(new ReloadPayload());
        @Override
        public Id<? extends CustomPayload> getId() { return ID; }
    }

    @Override
    public void onInitialize() {
        PayloadTypeRegistry.playC2S().register(ReloadPayload.ID, ReloadPayload.CODEC);

        ServerPlayNetworking.registerGlobalReceiver(ReloadPayload.ID, (payload, context) -> {
            context.server().execute(() -> {
                var player = context.player();
                ItemStack stack = player.getMainHandStack();
                if (stack.isOf(AKS74U)) {
                    NbtCompound nbt = stack.getOrDefault(DataComponentTypes.CUSTOM_DATA, NbtComponent.DEFAULT).copyNbt();
                    int ammo = nbt.getInt("Ammo");
                    if (ammo < 30) {
                        int needed = 30 - ammo;
                        int found = 0;
                        for (int i = 0; i < player.getInventory().size(); i++) {
                            ItemStack invStack = player.getInventory().getStack(i);
                            if (invStack.isOf(AMMO_545)) {
                                int take = Math.min(needed - found, invStack.getCount());
                                invStack.decrement(take);
                                found += take;
                                if (found >= needed) break;
                            }
                        }
                        if (found > 0 || player.isCreative()) {
                            int newAmmo = player.isCreative() ? 30 : ammo + found;
                            nbt.putInt("Ammo", newAmmo);
                            stack.set(DataComponentTypes.CUSTOM_DATA, NbtComponent.of(nbt));
                            player.getItemCooldownManager().set(stack, 40);
                            player.getWorld().playSound(null, player.getBlockPos(), SoundEvents.BLOCK_IRON_TRAPDOOR_CLOSE, SoundCategory.PLAYERS, 1.0f, 1.6f);
                            player.sendMessage(Text.literal("§aПерезарядка: " + newAmmo + " / 30"), true);
                        } else {
                            player.sendMessage(Text.literal("§cНет патронов 5.45x39!"), true);
                        }
                    }
                }
            });
        });
    }
}
''',
    "src/main/java/com/arsenal/guns/Aks74uItem.java": '''package com.arsenal.guns;

import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.projectile.ProjectileUtil;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.EntityHitResult;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

public class Aks74uItem extends Item {
    public Aks74uItem(Settings settings) {
        super(settings);
    }

    @Override
    public ActionResult use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (user.getItemCooldownManager().isCoolingDown(stack)) {
            return ActionResult.FAIL;
        }

        NbtCompound nbt = stack.getOrDefault(DataComponentTypes.CUSTOM_DATA, NbtComponent.DEFAULT).copyNbt();
        if (!nbt.contains("Ammo")) {
            nbt.putInt("Ammo", 30);
        }
        int ammo = nbt.getInt("Ammo");

        if (ammo <= 0) {
            if (!world.isClient()) {
                world.playSound(null, user.getBlockPos(), SoundEvents.BLOCK_DISPENSER_FAIL, SoundCategory.PLAYERS, 1.0f, 1.8f);
                user.sendMessage(Text.literal("§cМагазин пуст! Нажми [R] для перезарядки"), true);
            }
            user.getItemCooldownManager().set(stack, 5);
            return ActionResult.FAIL;
        }

        if (!world.isClient() && world instanceof ServerWorld serverWorld) {
            if (!user.isCreative()) {
                ammo--;
                nbt.putInt("Ammo", ammo);
                stack.set(DataComponentTypes.CUSTOM_DATA, NbtComponent.of(nbt));
            }

            user.getItemCooldownManager().set(stack, 2);
            world.playSound(null, user.getBlockPos(), SoundEvents.ENTITY_GENERIC_EXPLODE.value(), SoundCategory.PLAYERS, 0.45f, 1.9f);

            Vec3d start = user.getEyePos();
            Vec3d look = user.getRotationVec(1.0f);
            double range = 45.0;
            Vec3d end = start.add(look.multiply(range));

            for (double d = 1.0; d < range; d += 2.0) {
                Vec3d p = start.add(look.multiply(d));
                serverWorld.spawnParticles(ParticleTypes.SMOKE, p.x, p.y, p.z, 1, 0, 0, 0, 0);
            }

            Box box = user.getBoundingBox().stretch(look.multiply(range)).expand(1.0);
            EntityHitResult hit = ProjectileUtil.raycast(user, start, end, box, e -> !e.isSpectator() && e.canHit(), range * range);

            if (hit != null) {
                Entity target = hit.getEntity();
                if (target instanceof LivingEntity living) {
                    living.timeUntilRegen = 0;
                    living.damage(serverWorld, serverWorld.getDamageSources().playerAttack(user), 3.0f);
                }
            }
            user.sendMessage(Text.literal("§6АКС-74У §7| §f" + ammo + " / 30"), true);
        } else {
            user.setPitch(user.getPitch() - 1.5f);
        }

        return ActionResult.CONSUME;
    }
}
''',

    "src/main/java/com/arsenal/guns/ArsenalGunsClient.java": '''package com.arsenal.guns;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

public class ArsenalGunsClient implements ClientModInitializer {
    private static KeyBinding reloadKey;

    @Override
    public void onInitializeClient() {
        reloadKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.arsenalguns.reload",
                InputUtil.Type.KEYSYM,
                GLFW.GLFW_KEY_R,
                "itemGroup.arsenalguns.tab"
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (reloadKey.wasPressed()) {
                if (client.player != null) {
                    ClientPlayNetworking.send(new ArsenalGunsMod.ReloadPayload());
                }
            }
        });
    }
}
'''
}

for p, content in files.items():
    if os.path.dirname(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)

print("Готово! Java-код и сборщик GitHub созданы.")
