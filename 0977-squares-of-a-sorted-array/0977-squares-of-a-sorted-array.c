/**
 * Note: The returned array must be malloced, assume caller calls free().
 */
int* sortedSquares(int* nums, int numsSize, int* returnSize) {
    int* result = malloc(numsSize * sizeof(int));
    *returnSize = numsSize;

    int left = 0, right = numsSize - 1;
    int k = numsSize - 1;

    while (left <= right) {
        int a = nums[left] * nums[left];
        int b = nums[right] * nums[right];

        if (a > b) {
            result[k] = a;
            left++;
        } else {
            result[k] = b;
            right--;
        }
        k--;
    }

    return result;
}