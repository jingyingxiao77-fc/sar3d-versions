import torch
from pytorch3d.ops import interpolate_face_attributes
from pytorch3d.renderer import DirectionalLights, SoftPhongShader
from pytorch3d.renderer.blending import softmax_rgb_blend
from pytorch3d.renderer.mesh.shading import _phong_shading_with_pixels


class SARDirectionalLights(DirectionalLights):
    """
    Compatibility wrapper for older project code.

    The repository references a SAR-specific light class, but the custom
    implementation is missing. The existing call sites only rely on the same
    constructor shape as DirectionalLights, so inheriting from it is enough
    to restore behavior.
    """


class SARSoftPhongShader(SoftPhongShader):
    """
    Compatibility shader for the missing custom SAR shader.

    Older training code passes extra keyword arguments such as `shadowmaps`
    and `lights_cameras`, and expects a tuple `(images, shadowmask)` back.
    The public PyTorch3D shader ignores these concepts, so we:

    1. accept and ignore the extra kwargs
    2. render via the standard SoftPhongShader
    3. return a zero-valued shadow mask with the shape expected by callers
    """

    def _compute_shadowmask(
        self,
        fragments,
        meshes,
        lights_cameras,
        shadowmaps,
    ):
        if shadowmaps is None or lights_cameras is None:
            return torch.zeros_like(fragments.zbuf)

        pix_to_face = fragments.pix_to_face
        bary_coords = fragments.bary_coords
        valid = pix_to_face >= 0

        if shadowmaps.dim() == 4 and shadowmaps.shape[-1] == 1:
            shadowmaps = shadowmaps[..., 0]
        shadowmaps = shadowmaps.to(device=fragments.zbuf.device, dtype=fragments.zbuf.dtype)

        verts = meshes.verts_packed()
        faces = meshes.faces_packed()
        faces_verts = verts[faces]
        world_points = interpolate_face_attributes(pix_to_face, bary_coords, faces_verts)

        n_batch, height, width, k_faces = pix_to_face.shape
        image_size = torch.tensor(
            [[shadowmaps.shape[1], shadowmaps.shape[2]]] * n_batch,
            device=fragments.zbuf.device,
            dtype=torch.int64,
        )

        flat_points = world_points.view(n_batch, -1, 3)
        light_screen = lights_cameras.transform_points_screen(
            flat_points,
            image_size=image_size,
        ).view(n_batch, height, width, k_faces, 3)
        light_proj = lights_cameras.transform_points(flat_points).view(
            n_batch, height, width, k_faces, 3
        )

        x = light_screen[..., 0].round().long()
        y = light_screen[..., 1].round().long()
        z = light_proj[..., 2]

        in_bounds = (
            (x >= 0)
            & (x < shadowmaps.shape[2])
            & (y >= 0)
            & (y < shadowmaps.shape[1])
        )
        safe_x = x.clamp(0, shadowmaps.shape[2] - 1)
        safe_y = y.clamp(0, shadowmaps.shape[1] - 1)

        batch_idx = torch.arange(n_batch, device=fragments.zbuf.device).view(-1, 1, 1, 1)
        sampled_depth = shadowmaps[batch_idx, safe_y, safe_x]

        finite_depth = torch.isfinite(sampled_depth) & torch.isfinite(z)
        depth_bias = 1e-3
        occluded = valid & in_bounds & finite_depth & (z > sampled_depth + depth_bias)
        return occluded.to(dtype=fragments.zbuf.dtype)

    def forward(self, fragments, meshes, **kwargs):
        cameras = super()._get_cameras(**kwargs)
        lights = kwargs.get("lights", self.lights)
        materials = kwargs.get("materials", self.materials)
        blend_params = kwargs.get("blend_params", self.blend_params)
        znear = kwargs.get("znear", getattr(cameras, "znear", 1.0))
        zfar = kwargs.get("zfar", getattr(cameras, "zfar", 100.0))
        shadowmaps = kwargs.pop("shadowmaps", None)
        lights_cameras = kwargs.pop("lights_cameras", None)

        texels = meshes.sample_textures(fragments)
        colors, _pixel_coords = _phong_shading_with_pixels(
            meshes=meshes,
            fragments=fragments,
            texels=texels,
            lights=lights,
            cameras=cameras,
            materials=materials,
        )

        shadowmask = self._compute_shadowmask(
            fragments=fragments,
            meshes=meshes,
            lights_cameras=lights_cameras,
            shadowmaps=shadowmaps,
        )

        # Suppress returns from geometry hidden in the "light camera" depth map.
        colors = colors * (1.0 - shadowmask[..., None])

        images = softmax_rgb_blend(
            colors,
            fragments,
            blend_params,
            znear=znear,
            zfar=zfar,
        )
        return images, shadowmask
