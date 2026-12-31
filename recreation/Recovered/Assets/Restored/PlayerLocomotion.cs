using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Recovered movement for PlayerLocomotion (guid 905d812fdcfac0b284dc07ceaad98046 is DynamicBone; this class is not on the
// prefab in the original build: it is created by PlayerController.Initialize). Field names follow evidence/move-fields.txt.
// Walk/run/jump constants are approximations: the native initializer (0x1806736f0) sets them through SmoothFloat values
// that could not be read statically with confidence.
public class PlayerLocomotion : MonoBehaviour {
    public int skipFrameCameraCount;
    public int skipGravityCount;
    public float gravity = -18f;
    public float jumpPower = 4.2f;
    public float verticalPower;
    public float walkSpeed = 1.6f;
    public float runSpeed = 3.6f;
    public float crouchSpeed = 0.9f;
    public float mouseSensitivity = 2.2f;
    public float pitchMin = -80f, pitchMax = 80f;
    public float standHeight = 1.6f, crouchHeight = 1.05f;
    public float standEye = 1.45f, crouchEye = 0.95f;

    public CharacterController characterController {get; private set;}
    public PlayerController controller {get; private set;}
    public float Yaw {get; private set;}
    public float Pitch {get; private set;}
    public bool IsCrouching {get; private set;}
    public bool IsRunning {get; private set;}
    public bool IsGrounded => characterController && characterController.isGrounded;
    public float CurrentMoveSpeed {get; private set;}
    public Vector2 MoveInput {get; private set;}
    public bool IsStrafe {get; set;}
    public Vector3 Velocity {get; private set;}
    public float EyeHeight => IsCrouching ? crouchEye : standEye;
    public bool ControlEnabled = true;
    public GearLab Inspection {get;set;}
    public bool EditingGearSearch {get;set;}

    // Deterministic input for batch-mode Play verification (no physical mouse/keyboard in -batchmode).
    public static bool TestMode;
    public static Vector2 TestMove;
    public static Vector2 TestLook;
    public static bool TestJump, TestRun, TestCrouch;

    public void Initialize(PlayerController owner) {
        controller = owner;
        characterController = owner.GetComponent<CharacterController>();
        Yaw = transform.eulerAngles.y;
        Pitch = 0f;
        verticalPower = 0f;
        ApplyHeight(false);
    }

    public void SetYaw(float yaw) { Yaw = yaw; }
    public void ResetVertical() { verticalPower = 0f; }
    public void OnWarp() { verticalPower = 0f; }

    void ApplyHeight(bool crouch) {
        if(!characterController) return;
        float h = crouch ? crouchHeight : standHeight;
        if(Mathf.Abs(characterController.height - h) > 0.001f) {
            characterController.height = h;
            characterController.center = new Vector3(0f, h * 0.5f, 0f);
        }
    }

    void Update() {
        if(!characterController || !ControlEnabled) return;
        float dt = Time.deltaTime;
        if(dt <= 0f) return;

        Vector2 move, look;
        bool jump, run, crouch;
        bool studio=Inspection && Inspection.isActiveAndEnabled;
        if(EditingGearSearch || (studio && Inspection.BlockControls)) {
            move = look = Vector2.zero;
            run = crouch = jump = false;
        } else if(TestMode) {
            move = TestMove; look = TestLook * 100f * dt;
            jump = TestJump; run = TestRun; crouch = TestCrouch;
        } else {
            move = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
            look = new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y")) * mouseSensitivity;
            // PlayerAction.asset binds Space to CloseClothesA. TestJump is a physics probe only.
            jump = false;
            bool openA=!studio && Input.GetKeyDown(KeyCode.E), close=Input.GetKeyDown(KeyCode.Space), openB=Input.GetKeyDown(KeyCode.Q);
            if(studio && Inspection.Previewing)close=openB=false;
            if(openA || close || openB)
                controller.GetComponent<GearInventory>()?.HandleClothing(openA,close,openB);
            run = Input.GetKey(KeyCode.LeftShift);
            crouch = Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.C);
        }
        if(move.sqrMagnitude > 1f) move.Normalize();
        Vector3 travel=Vector3.zero;
        if(studio && !TestMode){
            travel=Quaternion.Euler(0,Inspection.ViewYaw+180f,0)*new Vector3(move.x,0,move.y);
            if(travel.sqrMagnitude>.0001f)
                Yaw=Mathf.MoveTowardsAngle(Yaw,Mathf.Atan2(travel.x,travel.z)*Mathf.Rad2Deg,640f*dt);
            // The player controller selects its forward walk/run cycle in the new facing.
            move=Vector2.up*move.magnitude;
            look=Vector2.zero;
            IsStrafe=false;
        }
        MoveInput = move;

        // Mouse look: yaw turns the player root, pitch tilts the camera.
        Yaw += look.x;
        Pitch = Mathf.Clamp(Pitch - look.y, pitchMin, pitchMax);
        transform.rotation = Quaternion.Euler(0f, Yaw, 0f);

        IsCrouching = crouch;
        ApplyHeight(crouch);
        IsRunning = run && !crouch && move.y > 0.1f;

        float speed = crouch ? crouchSpeed : (IsRunning ? runSpeed : walkSpeed);
        Vector3 dir = Quaternion.Euler(0f, Yaw, 0f) * new Vector3(move.x, 0f, move.y);
        Vector3 horizontal = (studio && !TestMode?travel:dir) * speed;
        CurrentMoveSpeed = horizontal.magnitude;

        bool grounded = characterController.isGrounded;
        if(grounded && verticalPower < 0f) verticalPower = -2f;
        if(grounded && jump && !crouch) verticalPower = jumpPower;
        verticalPower += gravity * dt;
        Velocity = new Vector3(horizontal.x, verticalPower, horizontal.z);
        Vector3 before=transform.position;
        characterController.Move(Velocity * dt);
        if(studio && !TestMode){
            var step=transform.position-before;step.y=0;
            CurrentMoveSpeed=Mathf.Min(speed,step.magnitude/dt);
            if(CurrentMoveSpeed<.025f){CurrentMoveSpeed=0;MoveInput=Vector2.zero;}
        }
    }
}
}
